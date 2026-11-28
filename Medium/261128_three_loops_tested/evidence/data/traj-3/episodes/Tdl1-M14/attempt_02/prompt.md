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

Memory store mem_e7ee7fea7f3b78e5f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN, browser game, plain JS, no build step)

Paths are relative to the project root (the folder containing SPEC.md, index.html, js/, css/).

- `index.html` (~42 lines): loads the scripts in `js/`. Serves from `file://`; test mode is `?test=1`.
- `js/sim.js` (~800 lines): pure simulation, no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(...)`.
  - Sim object has `reset(opts)`, `step(input)`, `getState()`, and a `debug` object (`setPlayer`, `eatBits`, `clearDrones`, ...).
  - Classic maze: `MAZE` template. Endless mode (SPEC §14): `reset({mode:'endless', seed, ...})`, chunk templates `S, A–F`, chunk generation after each tick, `tileAt`, Spark eating/chain logic before the tick section.
- `js/main.js` (~343 lines): page shell. Real-time loop, input, HUD, overlay, camera controls, and the test hook.
  - It builds `SparkRun.debug` by copying from `sim.debug`. **Any debug method the test harness calls must exist on `sim.debug` first, or it is undefined on `SparkRun.debug`.**
  - It also exposes `SparkRun.endless` (e.g. `tileAt`).
- `js/render.js` (~280 lines): 2D renderer. Reads `s.tiles[r][c]` directly (around lines 231–272).
- `js/view3d.js` (~217 lines): 3D renderer. Its `render()` path reads `s.tiles` directly, and `step()` calls it without a try.
- `js/audio.js` (~59 lines), `css/style.css` (~147 lines).

Gotchas:
- In endless mode `s.tiles` is empty, so any renderer reading `s.tiles[r][c]` throws. Guard reads (null-check or use `SparkRun.endless.tileAt`) in both `render.js` and `view3d.js`.
- Scripts are IIFEs with `'use strict'`; there are no module exports to import from Node. To test in Node, read the file and `eval` it with `global.window = {}`, then use `window.SparkSim.create({})`.

## pitfalls.md
# Pitfalls that made the verifier fail

1. **Missing debug hook crashes the whole test group.** Attempt 1 passed 120/123; AC-13.4, 13.5 and 13.6 crashed with `S.debug.clearDrones is not a function`. The verifier calls hooks through `SparkRun.debug`, which `main.js` copies from `sim.debug`. Adding the method to `sim.js` alone is not enough to be safe: check that `main.js` forwards it. Attempt 2 added `clearDrones()` to `sim.debug` (no-op in classic mode, empties drones in endless) and reached 123/123.
   - Self-check: before finishing, grep the verifier-facing names in the SPEC (section 11 acceptance criteria and §14 hooks) and confirm each exists on `sim.debug` and on `SparkRun.debug`.

2. **Renderers crash in endless mode.** Endless has no `s.tiles`. Guard every direct `s.tiles[r][c]` read in `render.js` and `view3d.js`, not only one of them.

3. **Test-author mistakes look like game bugs.** Attempt 1 saw failures that were its own test's fault:
   - Expecting Spark to move the full distance through a wall (column 13 has a wall at row −6 in template S, so Spark stops at −5).
   - Reading speed from a Spark that had already stopped. Set the position and step once, then measure.
   - `debug.eatBits` returns nothing; read state after calling it.
   - Resetting with `phase:'playing'` and then asserting `ready`.
   Choose open rows/columns and read the state fresh before judging a failure.

4. **Classic regression after endless.** A classic `reset()` after an endless game must return exactly the classic start state. Attempt 1 let endless scores update `highScore`, which showed up as the only difference in its comparison. Attempt 2 stopped endless games from writing `highScore`, and the verifier passed. Keep the classic reset path independent of endless state.

## spec_notes.md
# Spec details that were easy to misread (SPEC.md v1.2, section 14 = endless OVERFLOW)

- **§14.2 mulberry32** must match the spec text exactly. Attempt 2 rewrote it to the spec form; output was unchanged, but the rewrite matches the text directly.
- **Chunks:** chunk 0 is template `S`; later chunks come from `mulberry32(seed + 1000)`. Generate chunks while `topRow > player.y − 40`, and log a `chunk` event for each.
- **Templates:** §14.11 gives 16 rows per template, with checked row widths. Verify your template strings against §14.11 with a script rather than by eye.
- **Drone markers** in templates become `.` tiles in the world.
- **Endless state:** `lives` 1, `level` 1, `bitsRemaining` −1, and the full `endless` object from §14.10 (keys include `chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain, bestChain, overflows, loadout, power, pickups, beam, fire, viewTop`). Classic `reset()` gives `gameMode:'classic'` and `endless:null`.
- **`highScore` under endless:** §7.11 implies endless scores can raise the high score live. Attempt 1 implemented that; attempt 2 chose not to let endless games write `highScore` so the classic reset matches exactly (AC-13.7). The verifier passed attempt 2. Attempt 2 flagged this as a judgement call; treat it as open and keep the choice consistent with AC-13.7.
- **No external resources:** the game must not use `Math.random`, `eval`, `new Function`, or `http(s)://` URLs. Attempts were checked with grep for these.

## workflow.md
# Workflow that worked (fewer attempts, fewer turns)

- **Read first, then grep the hook chain.** Attempt 2 finished in 16 turns (verifier 123/123); attempt 1 took 46 turns and still had 3 crashes. Attempt 2 read the spec §14 and then traced the failing call (`S.debug.clearDrones`) to `main.js` and `sim.js` before editing.
- **Keep scratch files out of the project.** Put test scripts in the session scratchpad, not in `js/`, `css/`, or a new folder in the workspace. Attempt 2 created an empty `scratch/` folder by mistake and had to remove it.
- **Shell quoting:** compound bash commands with brace expansion and quotes were rejected (`Contains brace with quote character`), and a `sed -i` chain needed approval. Write scripts with the Write tool, then run `node <file>` in a separate command. Use the Edit tool for in-file changes.
- **Self-checks that caught real problems:**
  - Node: `new vm.Script(fs.readFileSync(f))` for syntax on `sim.js`, `main.js`, `view3d.js`.
  - Node: compare template rows and widths to §14.11; compare chunk sequence to `mulberry32(seed+1000)`.
  - Node: diff a fresh classic `reset()` state against the state after an endless game.
  - Browser (Playwright, `file://…index.html?test=1`): run an endless game, check endless state keys, assert no page errors.
  - Classic regression: run a 20,000-tick soak and the level-complete rule (AC-2.10) after each change to the sim.
- **Check the hook surface, not just the logic.** The verifier calls debug methods by name. A missing method fails a whole group, even when the logic is right.
