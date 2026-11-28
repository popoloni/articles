# SPARK RUN codebase (browser game, plain JS, no build step)

Layout (lane root holds SPEC.md, index.html, css/style.css, js/*.js):
- `js/sim.js`: simulation in one IIFE closure. No DOM, no wall-clock time. Top constants: `W = 27, H = 29`,
  `DIRS`, `OPP`, `ORDER`, `NAMES` (drone type names, ~line 36-41). Key functions: `createSim` (state `s`,
  ~line 52), `reset(opts)`, `startOverload` (~line 64), `chooseDir(d)` (~line 74), `updateSpark` (~line 85),
  `chaseTarget(d)` (~line 99), `die()`, `refreshDerived`, `endlessTick` (endless drone AI, glitch step,
  collisions), and `sim.debug` (test hooks).
- `js/endless.js`: endless templates (six 27x16 chunks S, A-F, with wall borders), `mulberry32`, template
  parsing. Drone markers `H L Z F W` in templates become endless drones. Exposed as `window.SparkEndless`.
  Loaded from index.html before the other scripts.
- `js/main.js`: page shell and loop. Builds `window.SparkRun` (reset, step, getState, debug, endless, view3d).
  Its `debug` object wraps every `sim.debug` key (~lines 278-280), so new keys need no main.js edit.
  Endless snapshot is `endless: sim.endless` (~line 298). The renderer is at `SparkRun.view3d`
  (e.g. `SparkRun.view3d.setView('3d')`), not at the top level.
- `js/render.js` (2D canvas) and `js/view3d.js` (3D) read sim state only. The 3D drone loop is ~lines 155-172
  of view3d.js. `drawDrone` in render.js falls back safely for unknown drone names.
- `js/audio.js`, `css/style.css`: not touched through M15.

Hook wiring:
- Add a test hook by adding it to `sim.debug` in sim.js. main.js picks it up automatically.
- `setFlags` in `sim.debug` takes a flag object (`invulnerable`, `freezeDrones`, `freezeGlitch`, ...). Flags
  persist until `reset`. New flags go there.
- Classic mode must stay unchanged. Guard endless-only behaviour with `gameMode === 'endless'`.
- Classic `reset()` gives `gameMode: 'classic'`, `endless: null`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- Drone hooks (M15): `debug.spawnDrone(type, tileX, tileY, dir?)` returns the new id, or null outside endless.
  `setDrone` takes a numeric id in endless and a name in classic. `clearDrones` empties endless drones only
  in endless mode.

Endless state (`s.endless`):
- M14: `glitchY`, `glitchSpeed`, `freezeGlitch`, `distance`, `bestDistance` (one shared distance helper).
- M15: `s.drones` is kept ordered by `id`. Drones spawn from markers as chunks generate, row-major, with
  increasing ids. `droneLost` is now live: glitch kills emit it (it was inert before M15).
- Drone AI in endless (M15): hunter speed 6.5 and chases Spark's tile. Sleeper wakes at Manhattan <= 6 and
  sleeps again beyond 12. Lancer has a 12-tile sight range and charges along a line. Frightened speed is 4.
  Frozen drones are handled inside `endlessTick` (see pitfalls.md).
