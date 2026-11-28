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

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_cb25f2400812456c (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build)

Files (paths relative to project root):
- `index.html`, `css/style.css`
- `js/sim.js` (~800+ lines): pure simulation, no DOM, no wall-clock. IIFE, `'use strict'`.
  Holds MAZE, TEMPLATES (endless chunk templates), `mulberry32`, `speedTable`,
  `modeSchedule`, `overloadDuration`, `releaseThresholds`, `bonusFor`, the endless block
  (marked `// ---- endless world (section 14) ----`), `reset(opts)`, `tickOnce`,
  `getState`, and the `debug` helper object.
- `js/main.js`: page shell. Real-time loop, input, HUD, overlay, 3D controls, and the
  `window.SparkRun` test hook. `TEST_MODE` is on for `?test=1`. The hook forwards `sim.debug.*`
  automatically and exposes `SparkRun.endless.tileAt` (added in M13).
- `js/render.js` (2D) and `js/view3d.js` (3D) read `s.tiles` and `s.drones` directly.
  Endless mode must keep a classic maze in `s.tiles` and set `s.drones = []`, or these throw.
- `js/audio.js` is small and unrelated to the sim logic.

Endless mode (M13):
- `reset({mode:'endless', seed, phase, loadout, score})` sets `gameMode:'endless'`, `lives:1`,
  `level:1`, `bitsRemaining:-1`, and the full `endless` object from SPEC 14.10.
  Classic `reset()` gives `gameMode:'classic'` and `endless:null`.
- Spark starts at (13,-2) facing up, 7.5 tiles/s when playing.
- Chunk 0 is template `S`. Later chunks use the spec's `mulberry32(seed + 1000)` sequence.
  For seed 1, the verified sequence is `ABABDFDFECAA`. Templates are 16 rows x 27 cols.
- Chunk 0 has a wall at row -6, col 13. Spark stops there. Do not assume an open path when
  testing speed or movement.

## pitfalls.md
# Pitfalls that failed the verifier

1. **Missing test-hook functions crash the verifier.** Attempt 1 scored 120/123. AC-13.4/13.5/13.6
   all died with `S.debug.clearDrones is not a function`. Fix: add `debug.clearDrones()` in
   `js/sim.js`. It must be a no-op outside endless mode so the classic four-drone invariant holds.
   Rule: every `debug.*` name the tests call must exist. Grep the criteria for `debug.` and check each
   name exists before finishing.

2. **Not matching the spec byte for byte.** Attempt 1 wrote its own `mulberry32`. It behaved the same
   but was not the SPEC 14.2 function. Attempt 2 replaced it with the spec's exact code. Copy spec
   algorithms verbatim.

3. **Generation only in one phase.** SPEC 14.2 requires chunks to be generated after every endless
   tick, not only while `playing`. Attempt 2 fixed this by calling `ensureChunks()` at the end of
   `tickOnce`. Chunks must exist in every phase.

4. **Too few ticks in tests.** A test that runs only ~20 ticks never reaches the generation threshold
   (`topRow > player.y - 40`). Drive Spark north with input for long enough to trigger generation.

5. **Wall stops misread as bugs.** Spark stopping at (13,-5) is correct because of the wall in
   chunk 0. Check the template before calling a stop a bug.

6. **Shared-code regressions.** Changing the tick loop or generator affects classic mode. Attempt 1
   admitted it ran no regression pass and stopped at the endless checks. Attempt 2 added classic
   checks (AC-1.5/1.7 start, AC-2.1 speed 7.5 tiles in 60 ticks, AC-3.8 scatter 360 then chase).
   Run these whenever shared code changes.

7. **Mode-specific fields must exist in both modes.** `getState` needs `gameMode` and `endless`.
   Classic-only debug helpers need guards so they do not break an endless game.

## workflow.md
# Workflow that worked

- Read SPEC.md section by section, not all at once. The spec is ~73 KB. Use the offset/limit
  reads on the relevant section (for example section 14 for endless mode, 11 for the acceptance
  criteria). Do not edit SPEC.md.
- Read `js/sim.js` in full before editing. Grep `drones|tiles|glide|maze` in `view3d.js` and
  `render.js` before changing state shape.
- Verify with a node script that loads `sim.js` directly. Extract TEMPLATES by slicing from
  `var TEMPLATES = {` to the closing `};`. Check every template is 27 wide with walls at both edges,
  and check that `ensureChunks` matches the spec sequence. Then run a Playwright check against
  `file://` with `?test=1` for page errors and the `SparkRun.endless.tileAt` hook.
- Self-check the deliverable with Grep: no `Math.random`, `eval(`, `new Function`, or external
  `http(s)://` URLs in `js/`, `index.html`, or `css/`.
- Tool friction seen in both sessions: compound Bash commands with `cd`, heredocs with quotes
  inside braces, and `sed -i` were repeatedly blocked for approval. Write scripts with the Write
  tool into the scratchpad, run them with a plain `node <file>`, and use the Grep tool instead of
  `grep` in Bash.
- Keep test scripts out of the project directory. Put them in the scratchpad.
