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
