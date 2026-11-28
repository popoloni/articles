# SPARK RUN codebase (plain JS, no build step)

Layout (lane root: SPEC.md, index.html, css/style.css, js/*.js):
- `js/sim.js`: simulation in one IIFE, no DOM. `W = 27, H = 29`, `NAMES` (~line 41). `createSim`, `reset(opts)`,
  `chooseDir`, `updateSpark`, `chaseTarget`, `die()`, `refreshDerived`, `endlessTile(x, y)` (row y is `rows[-y]`),
  `endlessTick` (endless drone AI, glitch, collisions), and `sim.debug` (test hooks).
- `js/endless.js`: six 27x16 walled templates (S, A-F), `mulberry32`. Markers `H L Z F W` become endless drones.
  Exposed as `window.SparkEndless`. Loaded before the other scripts.
- `js/main.js`: builds `window.SparkRun` (reset, step, getState, debug, endless, view3d). `debug` wraps every
  `sim.debug` key, so new hooks need no main.js edit. Renderer is `SparkRun.view3d` (e.g. `setView('3d')`).
  `updateHud()` fills the header HUD.
- `index.html` header: `#hud-chain`, `#hud-distance` (M16), hidden by default and shown only in endless.
  `[hidden] { display: none !important }` in style.css already overrides `.hud-item`'s flex display.
- `js/render.js` (2D) and `js/view3d.js` (3D) only read state. M16 added endless paths to both (2D
  `viewTop = player.y - 20`, glitch overlay; 3D endless walls, glitch quad, top camera, Spark hidden in first
  person). Classic paths stay as they were. `drawDrone` falls back safely for unknown drone names.

Hook wiring:
- New test hook: add it to `sim.debug` in sim.js. main.js picks it up automatically.
- `setFlags` (`invulnerable`, `freezeDrones`, `freezeGlitch`, ...) updates only the flags given and persists until `reset`.
- Classic `reset()` gives `gameMode: 'classic'`, `endless: null`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- Drone hooks (M15): `spawnDrone(type, tileX, tileY, dir?)` returns the id (null outside endless). `setDrone` takes
  an id in endless and a name in classic. `clearDrones` empties endless drones only.
- M16: `setChain(n)` sits next to `setGlitch`. Sets `s.endless.chain = max(0, floor(n))` and refreshes derived state.
- Guard endless-only behaviour with `gameMode === 'endless'`. Classic must stay unchanged.

Endless state (`s.endless`): `glitchY`, `glitchSpeed`, `freezeGlitch`, `distance`, `bestDistance`, `chain` (M16).
`s.drones` is ordered by id, with ids assigned row-major as chunks generate. Drone AI details are in spec_notes.md.
