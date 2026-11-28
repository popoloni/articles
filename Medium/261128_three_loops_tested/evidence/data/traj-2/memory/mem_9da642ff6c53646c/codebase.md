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
