# SPARK RUN codebase (plain JS, no build step)

- `js/sim.js`: sim in one IIFE, no DOM. `W=27, H=29`, `NAMES` (~l.41). `createSim`, `reset(opts)`, `chooseDir`,
  `updateSpark`, `chaseTarget`, `die()`, `refreshDerived`, `emit(type, details)` (~l.71; `s.events` capped at 50), `sim.debug`.
- Endless in sim.js (~l.390-490): `endlessTopRow()`, `generateChunks()`, `endlessTile(x, y)` (row y is `rows[-y]`), `endlessEat`.
  `endlessTick` (~l.849): updateSpark, endlessTileChange, endlessEat, drones (skipped when frozen), collisions, glitch.
- `js/endless.js`: six 27x16 walled templates (S, A-F), `mulberry32`. Markers `H L Z F W` become drones. `window.SparkEndless`. Loaded first.
- `js/main.js`: builds `window.SparkRun` (reset, step, getState, debug, endless, view3d). `debug` wraps every `sim.debug`
  key, so new hooks need no main.js edit. `announce(text)` (~l.60) is the only announcer: it clears, then sets text. `updateHud()`.
- `index.html`: `#hud-chain`, `#hud-distance`, hidden unless endless. The `[hidden]` rule in style.css overrides `.hud-item`.
- `render.js` (2D) and `view3d.js` (3D) only read state. Endless paths exist in both (2D `viewTop = player.y - 20`).
  Classic paths unchanged. `drawDrone` falls back safely for unknown names.

Hooks:
- Sim-to-UI: `onAnnounce` (M17), passed by main.js and routed to `announce()`.
- `setFlags` updates only the flags given and persists until `reset`.
- Classic `reset()`: `gameMode:'classic'`, `endless:null`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- M15: `spawnDrone(type, x, y, dir?)` returns the id (null outside endless). `setDrone` takes an id (endless) or a name
  (classic). `clearDrones` acts in endless only.
- M16: `setChain(n)` sets `s.endless.chain = max(0, floor(n))`. M17: it also raises the best chain. Grep for `bestChain` before use.
- Guard endless-only code with `gameMode === 'endless'`.

Endless state (`s.endless`): `glitchY, glitchSpeed, freezeGlitch, distance, bestDistance, chain, bestChain`.
`s.drones` is ordered by id, assigned row-major as chunks generate. Drone AI: spec_notes.md.
