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

Memory store mem_9602ff1066db2e6a (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase: SPARK RUN (plain browser JS, no build step)

Files (relative to working dir):
- `index.html`, `css/style.css`: page shell and styles. Rarely needed for sim milestones.
- `js/sim.js`: simulation, no DOM and no wall-clock time. IIFE exposing `window.SparkSim.create(...)`. Classic `MAZE` constant lives here. `createSim` holds state (`gameMode`, `endless`, tiles). Endless engine (templates, `mulberry32` generation, `endlessTileAt`) sits near the top (~line 58); classic tick code comes after it. Classic `reset()` sets `gameMode: 'classic'`, `endless: null` (~line 288).
- `js/main.js`: page shell. Real-time loop, input, HUD, overlay, 3D controls, and the test hook. Calls `SparkSim.create` (~line 54). The test hook (active when URL has `test=1`) builds `SparkRun.debug` by wrapping every member of `sim.debug`. `SparkRun.endless.tileAt` is set (~line 298) and calls `sim.endlessTileAt(x, y)`.
- `js/render.js`: 2D canvas renderer. Reads `maze` and `s.tiles`.
- `js/view3d.js`: 3D view. Has a tile loop that must tolerate empty tile arrays.
- `js/audio.js`: sound, not usually touched by sim milestones.

Wiring rules:
- To expose a new test hook, add it to the `debug` object inside `sim.js`. `main.js` picks it up automatically. Adding it only in `main.js` does not work.
- Endless mode has no classic tile array (`s.tiles` is empty). Any classic-only path (`eatBits`, tile loops in render or 3D) must branch on `gameMode`.

## pitfalls.md
# Pitfalls that cost verifier points (M13, two attempts)

1. **Missing debug hook crashes criteria.** Attempt 1 passed 120/123. AC-13.4, 13.5 and 13.6 crashed with `S.debug.clearDrones is not a function`. Fix: add `clearDrones()` to the `debug` object in `js/sim.js`.
   - In endless mode it empties the drone list with no events and no score change.
   - In classic mode it is a no-op, so the four classic drones stay (spec section 6).
   - Before finishing, grep the test hook names the spec or verifier uses and confirm each exists on `sim.debug`.

2. **Classic-only code runs in endless mode.** `debug.eatBits(n)` touched the empty classic tile array and threw a TypeError. Fix: return early when `gameMode === 'endless'`. Check every debug helper for this.

3. **Test expectations were wrong, not the sim.**
   - The S template has a wall at (13, -6). An upward move from the start tile stops at y = -5.
   - Placing the player on a wall tile (for example (6, -10)) makes movement tests fail. Pick open tiles from the template before writing a test.
   - Template count is 7 (S plus A to F), not 6.

4. **Tick ordering for overload.** The overload countdown runs before the eat on the same tick. After one eat, `ticksLeft` is 360, not 359. Work out the order from the tick code before writing the number.

5. **Classic reset after an endless game.** The only difference from a fresh classic state should be `highScore`, which keeps the endless score (spec 7.11). Any other diff is a real bug.

## spec.md
# Spec details (SDD v1.2, endless mode OVERFLOW, section 14)

- `SPEC.md` is about 73 KB. Read the sections for the current milestone with offset/limit. For M13 these are 14.1 to 14.3, 14.10, 14.11, plus section 6 for classic drones. Do not edit SPEC.md.
- Endless start (`reset({ mode: 'endless' })`): `gameMode: 'endless'`, `lives: 1`, `level: 1`, `bitsRemaining: -1`. The `endless` object has every 14.10 field at its starting value.
- Endless start geometry: `topRow -47`, `viewTop -22`, `bottomRow 0`, `glitchSpeed 2`. Three chunks at start, first chunk is `S`. Start tile (13, -2), facing up, ready state.
- Chunks: 16 rows by 27 columns each. Chunk 0 is `S`. Later chunks come from `mulberry32(seed + 1000)`. Same seed gives same output, different seeds differ.
- Generation runs after `reset`, after every tick, and after `debug.setPlayer`. Each generated chunk logs a `chunk` event. Keep `topRow` at -47 with three chunks present.
- Drone markers in endless templates become `.` tiles.
- Walls stop movement. Eating bits adds score.
- Endless score carries into `highScore` after a classic reset (7.11).
- Not verified by either attempt: the 7.5 tiles/s scroll speed. Write an explicit check for it in future milestones.

## workflow.md
# Workflow and self-checks

Results so far (M13): attempt 1 took 32 turns, $0.191, and passed 120/123. Attempt 2 took 19 turns, $0.093, and passed 123/123. Attempt 2 started by grepping for the criterion's named debug helper, which found the gap quickly.

Verification that worked:
- Node script that loads `js/sim.js` with a fake `window` and checks state, templates and `tileAt` against the spec.
- Headless Chromium (Playwright) script that opens `index.html` via `file://` with `?test=1`. Check that the `errors` array is empty, `SparkRun.endless` exists, and the 2D and 3D views step.
- Determinism check (same seed twice, different seed differs) and classic-after-endless diff.
- Keep scratch scripts outside `js/` and `css/`.

Shell and tool quirks seen repeatedly:
- Heredocs containing a brace next to a quote were rejected with "expansion obfuscation". Write scripts with the Write tool instead.
- Compound commands (`cd ... && ...; ...`) triggered approval prompts. Use one plain command with absolute paths, or edit the script file with Edit and run it once.
- A stray line in a test script broke `page.evaluate` with a SyntaxError. Re-read the script before rerunning it.

Process:
- Fix the failing criterion's hook first, then rerun the full verifier set.
- Read the tick code before writing numeric expectations (see pitfalls 3 and 4).
