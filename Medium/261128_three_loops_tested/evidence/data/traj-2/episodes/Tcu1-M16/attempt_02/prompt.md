You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M16 — Endless views. Make every acceptance criterion of M16 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M16.

Acceptance criteria of M16 (from SPEC.md section 11):
- **AC-16.1** [render] 2D: `viewTop = player.y − 20`; the pixel at Spark's centre is Spark's colour, also after Spark has moved far north (the view scrolls).
- **AC-16.2** [render] 2D: bits are drawn at their tiles and every pixel south of the glitch front is red-dominant.
- **AC-16.3** [camera] 3D: in the endless game the camera snaps after `reset` and glides by 13.4 towards the endless targets, including the endless `top` target; in `first` mode Spark is not drawn (classic and endless).
- **AC-16.4** [render] 3D: wall tops of the endless maze from above, and the five drone types in their colours (asleep sleeper darker).
- **AC-16.5** [render] 3D: the glitch quad is drawn in `#ef4444`.
- **AC-16.6** [dom] `#hud-chain` and `#hud-distance` show `chain` and `distance` during an endless game and are hidden in the classic game.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-16.6 [dom]: HUD values after moving north: expected ["3","3"], got ["chain","distance"]

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_fac41cdcc195f957 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build)

Files (paths relative to project root):
- `index.html`, `css/style.css`
- `js/sim.js` (~1300 lines): pure simulation, no DOM, no wall clock. IIFE, `'use strict'`.
  Holds MAZE, TEMPLATES, `mulberry32`, `speedTable`, `modeSchedule`, `overloadDuration`,
  `releaseThresholds`, `bonusFor`, the endless block (marked `// ---- endless world (section 14) ----`,
  starts near line 700), `die(cause)` (~673), `checkCollisions` (~682), `refreshDerived` (~439),
  `reset(opts)` (~947), `tickOnce` (~1113), `getState`, and the `debug` object (~1282).
- `js/main.js`: page shell, real-time loop, input, HUD, overlay, 3D controls, `window.SparkRun`
  test hook (`?test=1`). The hook forwards every `sim.debug.*` key automatically, so a new debug
  helper needs no edit in main.js. Exposes `SparkRun.endless.tileAt`.
- `js/render.js` (2D) and `js/view3d.js` (3D) read `s.tiles` and `s.drones` as objects.
- `js/audio.js` is unrelated to sim logic.

Endless mode (M13):
- `reset({mode:'endless', seed, phase, loadout, score})` sets `gameMode:'endless'`, `lives:1`,
  `level:1`, `bitsRemaining:-1`, and the `endless` object from SPEC 14.10. Classic `reset()` gives
  `gameMode:'classic'` and `endless:null`.
- Spark starts at (13,-2) facing up, 7.5 tiles/s when playing.
- Chunk 0 is template `S`; later chunks use the spec's `mulberry32(seed + 1000)` sequence. Seed 1
  gives `ABABDFDFECAA`. Templates are 16 rows x 27 cols.
- Chunk 0 has a wall at row -6, col 13, so Spark stops there. Check the template before calling a stop a bug.
- STALE: older notes said endless mode must set `s.drones = []`. Since M15 endless mode fills `s.drones`
  with real drone objects. Render handles them (M15 page smoke test: no errors).

Glitch hazard (M14, endless block):
- `glitchY` starts at 6 and moves only on `playing` ticks, in a glitch step inside the endless playing
  tick. Speed is `min(6, 2 + 0.25 * floor(playTicks / 600))` tiles/s, tripled while
  `glitchY - player.y > 20`. `getState` reports `glitchY` and `glitchSpeed`.
- When `glitchY - player.y < 0.5`, `die('glitch')` runs: lives go to 0, `death` event with
  `cause:'glitch'`. It ignores `invulnerable`.
- Test helpers: `freezeGlitch` flag (in `setFlags`) and `debug.setGlitch`.

Endless drones (M15, all in the endless block of `js/sim.js`):
- Spawn: when a chunk is generated (`ensureChunks`, ~740), each marker spawns a drone in row-major
  order. Map: `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper (`ENDLESS_TYPE`, ~802).
  Ids start at 1 per endless game and increase. `s.drones` stays ordered by id.
- API: `spawnDrone(type,x,y,dir?)` returns the id (null outside endless). `setDrone(id,...)` targets
  endless drones by id. `clearDrones` is a no-op outside endless.
- Behaviour: `eSight`, `eSpeedFor` (~903: asleep = 0, frightened = 4), `updateEndlessDrone`.
  Hunter 6.5 tiles/s, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps again beyond 12.
  Lancer sights along a clear row or column within 12, charges at 10 tiles/s, stops at walls.
- Collisions: `endlessCollisions` (~959). Active drone kills via `die('drone')` unless `invulnerable`.
  Asleep drones are harmless.
- Tick: `endlessPlayingTick` (~998) runs Spark movement, distance, collection, drone updates, then
  collisions. `refreshEndlessDerived` (~950) is already called from `refreshDerived` in endless mode.
- Classic tick loops over 4 drones with `updateDrone`, guarded by `freezeDrones`. Endless has its own path.

## pitfalls.md
# Pitfalls that failed the verifier

1. **Missing test-hook functions crash the verifier.** Attempt 1 scored 120/123: AC-13.4/13.5/13.6
   died with `S.debug.clearDrones is not a function`. Every `debug.*` name the tests call must exist.
   Grep the criteria for `debug.` and check each name before finishing. `clearDrones` must no-op outside endless.

2. **Copy spec algorithms verbatim.** Attempt 1 wrote its own `mulberry32`. It behaved the same but
   was not the SPEC 14.2 function, and the verifier rejected it. Use the spec's code exactly.

3. **Generate chunks in every phase.** SPEC 14.2 requires generation after every endless tick, not
   only while `playing`. The fix was calling `ensureChunks()` at the end of `tickOnce`.

4. **Tests need enough ticks.** About 20 ticks never reaches the generation threshold
   (`topRow > player.y - 40`). Drive Spark north long enough to trigger generation.

5. **Wall stops are not bugs.** Chunk 0's wall stops Spark, and lancers also stop at walls. Check
   the template first.

6. **Shared-code regressions.** Changes to the tick loop or generator affect classic mode. Run classic
   checks after any shared change: AC-1.5/1.7 start, AC-2.1 speed 7.5 tiles in 60 ticks, AC-3.8 scatter
   for 360 ticks then chase.

7. **Mode-specific fields must exist in both modes.** `getState` needs `gameMode` and `endless`.
   Classic-only debug helpers need guards so they do not break endless games.

8. **Idle Spark dies to the glitch in long tests (M14).** The glitch kills Spark within 0.5 tiles.
   Keep Spark about 10 tiles ahead of `glitchY`, or use `freezeGlitch` when the test is not about the glitch.

9. **`invulnerable` does not stop the glitch (M14).** `die('glitch')` ignores it. Do not use it to
   survive long tests.

10. **`freezeDrones` must also gate endless drones (M15, verifier 135/136).** AC-15.3 failed: an asleep
    sleeper on Spark's tile has distance 0, woke, and killed Spark. `endlessPlayingTick` called
    `updateEndlessDrone` without checking the flag; the classic path did check it. Fix (verifier 136/136):
    skip the drone update loop when `s.flags.freezeDrones`. Keep target computation and collisions running.
    SPEC 6 says frozen drones "do not move or change state, but targets are still computed."
    General rule: when a flag gates behaviour, check both the classic and the endless tick paths.

11. **Do not duplicate `refreshEndlessDerived`.** `refreshDerived` already calls it in endless mode.
    Attempt 2 added a second call, then removed it.

12. **Check your own test expectations.** In M15 attempt 1, two of its own checks were wrong: the
    score included a bit Spark ate that tick, and `drones.length === 0` fails because later chunks spawn
    drones. Confirm a failing check against the spec before changing the sim, and also check the test.

## workflow.md
# Workflow that worked

- Read SPEC.md one section at a time (~73 KB). Relevant ranges: section 14 (endless), section 6
  (test hook contract, `freezeDrones` near line 145), and the criteria for the current milestone
  (M15 near line 559). Do not edit SPEC.md. Before editing, grep the spec for the exact words of a
  failing criterion (for example "asleep") and read the rule text.
- Start from the verifier's failing line. Reproduce it in a scratchpad node script before touching
  `sim.js`. M15 attempt 2 fixed the failure in 17 turns ($0.011). Attempt 1 took 31 turns ($0.126) and
  spent most of them on a broad rewrite.
- Grep `endless|glitch|ensureChunks|tickOnce|debug|freezeDrones` in `js/sim.js` to find ranges. Grep
  `drones|tiles` in `render.js` and `view3d.js` before changing state shape.
- Verification pattern (M14 passed 129/129, M15 136/136):
  1. Node script in the scratchpad loads `sim.js` and checks each criterion, plus classic regressions.
     Run `node <file>` and filter for non-PASS lines. If a check fails, confirm the sim against the
     spec before changing the sim.
  2. `node --check js/sim.js`.
  3. Extract TEMPLATES (from `var TEMPLATES = {` to the closing `};`). Check each is 27 wide with walls
     at both edges, and that `ensureChunks` matches the spec sequence.
  4. Grep `js/`, `index.html`, `css/` for `Math.random`, `eval(`, `new Function`, `https?://`. Expect none.
  5. Playwright smoke test on `file://` with `?test=1`: no page errors, `SparkRun.endless.tileAt` works.
- After any fix, re-run the full check list, not only the failing case. Attempt 2 ran only its targeted
  script before reporting, and the verifier still passed.
- Tool friction: shell heredocs containing quotes inside braces were blocked ("expansion obfuscation").
  Write scripts with the Write tool, then run `node <file>`. `cd <dir> && node <file>` works.
  Keep scripts in the scratchpad, not the project directory.
