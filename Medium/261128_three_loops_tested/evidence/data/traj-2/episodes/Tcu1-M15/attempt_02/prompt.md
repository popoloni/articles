You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M15 — Endless drones. Make every acceptance criterion of M15 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M15.

Acceptance criteria of M15 (from SPEC.md section 11):
- **AC-15.1** [hook-contract] Drones spawn from the markers of generated chunks with increasing ids, their type, start `dir` and state; `drones` is ordered by `id`; `spawnDrone`, `clearDrones` and `setDrone(id, …)` work.
- **AC-15.2** [ai] Hunter: speed 6.5, target = Spark's tile, decision rule 7.5.
- **AC-15.3** [ai] Sleeper: asleep and harmless when far, wakes at Manhattan distance ≤ 6, sleeps again beyond 12.
- **AC-15.4** [ai] Lancer: idle until sighted along a clear row or column within 12 tiles, charges at 10 tiles/s in a straight line, stops at a wall; never sighted through walls.
- **AC-15.5** [ai] Faller (speed 4, prefers down, side rule) and sweeper (speed 5, horizontal, reverses at walls).
- **AC-15.6** [rules] Collisions: an active drone kills (`cause: 'drone'`), `invulnerable` protects, asleep drones are harmless; a core frightens active drones (speed 4), caught drones are destroyed and score 150, 300, 600, 1200.
- **AC-15.7** [glitch] Drones reached by the glitch are destroyed with `droneLost` events, and drones never move into discarded rows.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-15.3 [ai]: an asleep sleeper on Spark's tile is harmless (drones frozen with debug.setFlags({ freezeDrones: true }): per SPEC 6 they neither move nor change state): expected "playing", got "dying"

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_9da642ff6c53646c (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build)

Files (paths relative to project root):
- `index.html`, `css/style.css`
- `js/sim.js` (~800+ lines): pure simulation, no DOM, no wall-clock. IIFE, `'use strict'`.
  Holds MAZE, TEMPLATES (endless chunk templates), `mulberry32`, `speedTable`,
  `modeSchedule`, `overloadDuration`, `releaseThresholds`, `bonusFor`, the endless block
  (marked `// ---- endless world (section 14) ----`, starts near line 700), `reset(opts)`
  (near line 947), `tickOnce`, `refreshDerived` (near line 439), `die(cause)`, `getState`,
  and the `debug` helper object.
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

Glitch hazard (M14, all in the endless block of `js/sim.js`):
- `glitchY` starts at 6 and only moves on `playing` ticks, in a glitch step inside the endless
  playing tick. Speed is `min(6, 2 + 0.25 * floor(playTicks / 600))` tiles/s, tripled while
  `glitchY - player.y > 20`. `getState` reports `glitchY` and `glitchSpeed`.
- When `glitchY - player.y < 0.5`, `die('glitch')` runs. It sets `lives` to 0 and emits a
  `death` event with `cause: 'glitch'`. It ignores `invulnerable`.
- Rows far south of the glitch are discarded from the world store.
- Test helpers: a `freezeGlitch` flag (added to `setFlags`) and `debug.setGlitch`.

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

8. **Idle Spark dies to the glitch in long tests (M14).** The glitch advances during play and kills
   Spark once it closes to within 0.5 tiles. The M14 speed-schedule test left Spark at y=-2 and
   failed 3 checks around tick 229. The sim was correct; the test was wrong. Fix: keep Spark
   about 10 tiles ahead of `glitchY` in long runs, or use `freezeGlitch` when the test is not about
   the glitch.

9. **`invulnerable` does not stop the glitch (M14).** `die('glitch')` ignores it. Do not use
   invulnerability to keep a test alive past the glitch.

## workflow.md
# Workflow that worked

- Read SPEC.md section by section, not all at once. The spec is ~73 KB. Use the offset/limit
  reads on the relevant section (for example section 14 for endless mode, 11 for the acceptance
  criteria). Do not edit SPEC.md.
- Read `js/sim.js` in chunks before editing; Grep for `endless|glitch|ensureChunks|tickOnce|debug`
  first to find the right ranges. Grep `drones|tiles|glide|maze` in `view3d.js` and `render.js`
  before changing state shape.
- Verification pattern that passed M14 on the first attempt (verifier 129/129):
  1. Write a node script in the scratchpad that loads `sim.js` directly and checks each criterion,
     plus a few classic checks for regressions. Run it with `node <file>` and filter the output
     for non-PASS lines. A failed check may be a test-authoring error, so confirm the sim
     behaviour against the spec before changing the sim.
  2. Extract TEMPLATES by slicing from `var TEMPLATES = {` to the closing `};`. Check every
     template is 27 wide with walls at both edges, and check that `ensureChunks` matches the spec
     sequence.
  3. Grep the deliverable for `Math.random`, `eval(`, `new Function`, or `https?://` in `js/`,
     `index.html`, and `css/`. Expect no matches.
  4. Run a Playwright check against `file://` with `?test=1`. Confirm no page errors and that the
     `SparkRun.endless.tileAt` hook works.
- Tool friction: earlier notes say compound Bash commands with `cd`, heredocs with quotes inside
  braces, and `sed -i` were blocked for approval. In M14, `cd <dir> && node <file>` ran fine.
  Prefer the Write and Grep tools, and plain `node <file>` for scripts.
- Keep test scripts out of the project directory. Put them in the scratchpad.
