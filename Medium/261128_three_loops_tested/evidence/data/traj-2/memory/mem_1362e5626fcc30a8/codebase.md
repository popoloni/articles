# SPARK RUN codebase (browser game, plain JS, no build)

Paths are relative to the project root. Line numbers drift between milestones: grep for names.

- `index.html`, `css/style.css`. `js/audio.js` is unrelated to sim logic.
- `js/sim.js`: pure simulation, no DOM, no wall clock. IIFE, `'use strict'`. Holds MAZE, TEMPLATES,
  `mulberry32`, `speedTable`, `modeSchedule`, `PHASES` (~line 56), `emit(type, details)`, `die(cause)`,
  `checkCollisions`, `refreshDerived`, `reset(opts)` (~1040), `tickOnce` (~1115, `switch (s.phase)`),
  `getState`, `newGame`, `key(code)`, and the `debug` object (~1283, near the end).
  Endless block starts at `// ---- endless world (section 14) ----` (~line 700).
- `js/main.js`: page shell, real-time loop, input, HUD, overlay, 3D controls, `window.SparkRun` hook
  (active with `?test=1`).
  - `SparkSim.create({onSfx, onPhase, onMute, onTick, ...})` (~line 56) is where sim hooks are wired.
  - `announce(text)` (~line 30) writes `#announcer` (aria-live). It is called only from `onPhase`
    today; other events need a hook to be announced.
  - Every `sim.debug.*` key is forwarded automatically; a new debug helper needs no main.js edit.
  - The hook exposes `reset`, `step` (sim step plus 3D redraw), `endless.tileAt`, and debug helpers.
  - `view3d` is NOT on the hook (no `view3d.glide` or `view3d.snap`). Drive time with `SparkRun.step()`.
- `js/render.js` (2D) and `js/view3d.js` (3D) read `s.tiles` and `s.drones` as objects.
  - Endless: they read `s.endless.rows`. 2D `viewTop = player.y - 20`, so Spark sits 20.5 tiles below the
    top edge. Rows beyond the glitch front are drawn red-only.
  - 3D endless `top` camera target is `(13, 30, pz - 6)`, fov 50. First-person hides Spark.

Sim hooks and events:
- `hooks` is in scope inside sim.js. To surface a sim event to the page, add an optional `hooks.onX(s)`
  call next to the `emit(...)` and pass it from main.js. This works in both the real loop and the test hook.
- `emit` pushes to `s.events` (capped at 50). Events carry `tick` and `type`.

HUD:
- `index.html`: `#hud-chain` and `#hud-distance` are the VALUE elements (textContent = the number).
  Their labels `CHAIN` / `DISTANCE` are separate sibling spans. Both sit in `hud-endless` groups that
  are hidden in classic mode.
- `main.js` `updateHud()` writes them through `setText` (cached, writes only on change).

Game phases:
- Order: title, ready, playing, paused, dying, levelComplete, gameOver.
- `ready` lasts 120 ticks (`phaseTicks >= 120`) before `playing`. Tests that need `playing` should call
  `reset` with `phase:'playing'`, or wait 120 ticks.

Endless mode (M13):
- `reset({mode:'endless', seed, phase, loadout, score})` sets `gameMode:'endless'`, `lives:1`,
  `level:1`, `bitsRemaining:-1`, and the `endless` object from SPEC 14.10. Classic `reset()` gives
  `gameMode:'classic'` and `endless:null`.
- Spark starts at (13,-2) facing up, 7.5 tiles/s when playing.
- Chunk 0 is template `S`; later chunks use the spec's `mulberry32(seed + 1000)` sequence. Seed 1
  gives `ABABDFDFECAA`. Templates are 16 rows x 27 cols.
- Chunk 0 has a wall at row -6, col 13, so Spark stops there. Check the template before calling a stop a bug.
- Key `E` on the title screen starts an endless game (`key()` in sim.js, added in M16 attempt 2 per
  SPEC 14.9). Its effect on the verifier was not isolated.

Chains, bits and overflow (M17, endless block, SPEC 14.6–14.7):
- `chain` counts bits eaten in a row. Each eaten bit (big and magnet bits included) increments `chain`
  BEFORE its value is computed: value = `10 * (1 + floor((chain - 1) / 64))`. Bit 1 is worth 10,
  bit 65 is worth 20.
- The bit event carries `value` and `chain`. A `chainBroken` event reports the broken length.
- `endlessOverflow()` fires at the chain cap (255 in the spec): chain resets to 0, `overflows` +1,
  `bestChain` is kept, drones are cleared, and each cleared drone adds score. It emits `overflow`.
- Debug helpers for chain tests: `setChain`, `eatBits`, `setScore`, `setFlags`, `spawnDrone`, `setPlayer`.
- Spark's path can be all bits (column 13 in the M17 template). Eating every step then raises the chain
  each tick. Pick a start tile with an empty neighbour to test a break.

Glitch hazard (M14, endless block):
- `glitchY` starts at 6 and moves only on `playing` ticks. Speed is `min(6, 2 + 0.25 * floor(playTicks / 600))`
  tiles/s, tripled while `glitchY - player.y > 20`. `getState` reports `glitchY` and `glitchSpeed`.
- When `glitchY - player.y < 0.5`, `die('glitch')` runs (`cause:'glitch'`). It ignores `invulnerable`.
- Test helpers: `freezeGlitch` flag (in `setFlags`) and `debug.setGlitch`.

Endless drones (M15, endless block of `js/sim.js`):
- Spawn: `ensureChunks` (~730-740) spawns one drone per marker in row-major order. Map: `H` hunter,
  `L` lancer, `Z` sleeper, `F` faller, `W` sweeper (`ENDLESS_TYPE`, ~802). Ids start at 1 per game.
  `s.drones` stays ordered by id. Endless mode fills `s.drones` (an old note saying it stays empty is stale).
- API: `spawnDrone(type,x,y,dir?)` returns the id (null outside endless). `setDrone(id,...)`.
  `clearDrones` is a no-op outside endless.
- Behaviour: `eSight`, `eSpeedFor` (asleep = 0, frightened = 4), `updateEndlessDrone`.
  Hunter 6.5 tiles/s, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps beyond 12.
  Lancer sights a clear row or column within 12, charges at 10 tiles/s, stops at walls.
- Collisions: `endlessCollisions`. An active drone kills via `die('drone')` unless `invulnerable`.
  Asleep drones are harmless.
- Tick: `endlessPlayingTick` runs Spark movement, distance, collection, drone updates, then collisions.
  `refreshDerived` already calls `refreshEndlessDerived` in endless mode; do not call it again.
- Classic tick loops over the 4 drones with `updateDrone`, guarded by `freezeDrones`. Endless has its own path.
