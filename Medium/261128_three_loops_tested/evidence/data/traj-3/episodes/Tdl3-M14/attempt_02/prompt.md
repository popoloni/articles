You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M14 — The glitch. Make every acceptance criterion of M14 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M14.

Acceptance criteria of M14 (from SPEC.md section 11):
- **AC-14.1** [glitch] The glitch starts at 6 with speed 2, does not move in `ready` or `paused`, and moves 2 tiles in the first 60 `playing` ticks.
- **AC-14.2** [glitch] Speed schedule: 2.25 after 600 playing ticks, capped at 6; catch-up ×3 while `glitchY − player.y > 20`.
- **AC-14.3** [rules] The glitch kills Spark on contact (event `death` with `cause: 'glitch'`, `lives` 0, `dying` for 90 ticks, then `gameOver`), even when `invulnerable`.
- **AC-14.4** [generation] Rows more than 2 south of the glitch are discarded: `tileAt` returns `null`, `bottomRow` follows 14.2, and nothing can enter them.
- **AC-14.5** [rules] `distance` grows with northward progress, never decreases, and `bestDistance` follows it live.
- **AC-14.6** [glitch] `freezeGlitch` stops the glitch from moving but not from killing; `setGlitch` sets `glitchY`.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-14.2 [glitch]: catch-up triples the speed while glitchY - player.y > 20: expected 18, got 6

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_b484820951583218f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build step)

Spec: SPEC.md (SDD v1.2). Section 11 = acceptance criteria. Section 14 = endless mode OVERFLOW (M13–M20).

## Files and roles
- index.html: loads scripts with `defer`, in this order: sim.js, endless.js, audio.js, render.js, view3d.js, main.js. A new script must be added here before main.js.
- js/sim.js (~800 lines): pure simulation, no DOM, no wall-clock time. Exposes `window.SparkSim.create(...)`. Holds MAZE, mulberry32 RNG, speedTable, modeSchedule, reset / tickOnce / getState, and a `debug` object of test hooks.
- js/endless.js: `window.SparkEndless`. Chunk TEMPLATES (S, A–F; each 16 rows × 27 chars, '#' on both edges), `createWorld(seed)` with `generateNext()`, a row store behind `tileAt`, loadout validation.
- js/main.js: real-time loop (TICK_MS = 1000/60), input, HUD, overlay, test hook. Wraps every `sim.debug[k]` so it redraws and updates HUD. Publishes `window.SparkRun = { reset, getState, debug, endless: { tileAt } }`. TEST_MODE is enabled by `?test=1` in the URL.
- js/render.js (2D, reads maze[r][c]), js/view3d.js (3D projection), js/audio.js, css/style.css.

## Sim conventions
- Classic `reset()` must keep `endless: null`. Endless is selected with `reset({ mode: 'endless' })`.
- Chunks generate after every tick and reset, and emit `chunk` events.
- Chunk RNG is `mulberry32(seed + 1000)`. Reference sequences (verified): seed 1 → S,A,B; seed 2 → S,C,D,C,C,C; seed 3 → S,C,B,F,F,D; seed 7 → S,F,B,A,C,A. The 14.10 example ['S','C','A'] is illustrative only.
- Classic phase timing: phase 'ready' at tick 119, 'playing' at tick 120. Classic movement is 7.5 tiles/s.

## pitfalls.md
# Pitfalls that failed the verifier

1. Missing test hook crashes the whole criterion. Attempt 1 scored 120/123: AC-13.4, 13.5, 13.6 crashed with `S.debug.clearDrones is not a function`. Attempt 2 added `debug.clearDrones()` to sim.js and scored 123/123.
   - Fix pattern: the verifier calls hooks by name. Before finishing, grep every `debug.` and state key that the acceptance criteria mention and confirm each exists in sim.js's `debug` object and is exported through main.js's `window.SparkRun`.
   - `clearDrones` semantics that passed: in endless, empty the drone list with no events and no score change; in classic, do nothing.

2. Self-checks that pass can still miss hooks. Attempt 1 said "every M13 criterion passes" but its own script never called clearDrones. Cover every hook the criteria name, not only the ones you implemented.

3. Movement tests stopped at walls. Attempt 1's speed check stopped at a wall (1,-9) and measured nothing. Before asserting distance or speed, pick a start column that is open in the tile map, or read tiles with `endless.tileAt` first.

4. Template typos. Each of the seven templates must be 27 characters per row, 16 rows, with '#' on both edges. Check with a node script, then compare the templates to spec 14.11 character for character.

5. Spec examples are not outputs. Do not treat the illustrative chunk example in 14.10 as the seed-1 result. Use the reference sequences in codebase.md.

## workflow.md
# Workflow for the next milestones

1. Start by listing the workspace. Earlier milestone work persists in js/ (for example endless.js and sim.js from M13). Read the existing code before writing new code. Attempt 2 finished in 21 turns and $0.105 this way, against 35 turns and $0.196 for attempt 1, which rebuilt more.

2. Read SPEC.md in chunks. The file is about 73 KB, so use offset and limit. Read the milestone's section (for M13: section 14) and the acceptance criteria in section 11. Read sim.js and main.js in full before editing, since hooks and wrappers live there.

3. Make small, targeted edits to sim.js. Keep classic code paths unchanged. Gate new behaviour on the endless mode flag.

4. Verify with scripts run by node:
   - Write check scripts with the Write tool. Inline `cat <<EOF` heredocs and compound `cd && ...` commands were rejected by the shell in both attempts. Use absolute paths in node calls.
   - Use `require('playwright')` with a file:// URL to index.html plus `?test=1`. Assert no page errors.
   - For pure modules, load them in node with `global.window = {}` and `require`, then read `window.SparkEndless`.
   - Run a static grep over js/ and index.html for `Math.random`, `eval(`, `new Function`, and `http(s)://`. Attempt 2 passed this.
   - Run a classic regression check: classic `reset()` gives `endless: null`, phase timing, and movement.

5. Before finishing, check each hook named in the criteria (see pitfalls.md item 1). Report the results honestly, and say that the verifier decides.
