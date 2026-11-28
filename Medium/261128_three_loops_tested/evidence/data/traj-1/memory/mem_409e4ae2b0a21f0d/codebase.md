# SPARK RUN codebase (workspace root)

- `SPEC.md`: read-only, ~73 KB, read in ranges. Acceptance criteria in §11. Endless mode is §14 (milestones M13–M20, headed `### M15 — ...`; grep the heading).
- `index.html`: scripts load with `defer`. `js/endless.js` must load before `js/sim.js`.
- `js/sim.js` (~1260+ lines): IIFE, no DOM, no wall clock. `MAZE`, `mulberry32`, `createSim`, `reset`, `step`, `getState`, `window.SparkSim`. Line numbers drift; grep the function name.
- Speeds and targets (~281–335): `sparkSpeed`, overdrive, `computeTarget`/`endlessTarget`, `refreshDerived`.
- Classic drones: `droneSpeed`, `updateDrone` (~460); `s.drones` set in reset (~260). Endless drones reuse this movement code.
- Endless in sim.js: `endlessTile` (~189), `updateSpark`, `endlessEat` (shared bit-eating helper), `addChunk`, `breakChain` (~79).
- `checkCollisions` (~580): drone contact branches on the active power (fire destroys, stealth and invulnerability protect, bomb explodes, otherwise Spark dies).
- `endlessPlayingTick` (~670) runs §14.4 order: Spark move and collect, glitch move and contact (~690), drones, power and overload timers. Keep the glitch order unchanged.
- Power-ups (M18): pickups are `P` tiles (`tileOf(x, y) === 'P'`). `explodeBomb` and `endPower` are in sim.js; `endPower` already explodes the bomb, so never call both. A magnet sweep runs each endless tick.
- M15 endless drones: `newEndless` holds the id counter (starts at 1 per game). `addChunk` spawns a drone per marker `H`, `L`, `Z`, `F`, `W` in row-major order.
- `sim.debug` (end of sim.js): `setDrone(id, …)`, `clearDrones`, `spawnDrone(type, tileX, tileY, dir?)` (returns id), `setGlitch`, `freezeGlitch`, `setChain`, `setPlayer`, `givePower` (M18). Every hook must be a no-op in classic mode.
- `js/endless.js`: 7 chunk templates S, A–F (27×16, §14.11), seeded generator, loadout (`POWER_TYPES`, `DEFAULT_LOADOUT` ~138, `validLoadout`). Pure data and functions.
- `js/main.js`: loop, input, HUD, `TEST_MODE` with `test=1`. `window.SparkRun` (~280) exposes `reset`, `step`, `getState`, `debug` (wraps every `sim.debug` key, so new hooks appear automatically), `endless.tileAt`.
- `js/render.js` (drone draw ~255+; draws `P` pickups in 2D) and `js/view3d.js` (~150+; `PICKUP_COL` ~15, pickup sprites ~200) iterate `s.drones`. Endless drone names need guards in colour tables (M15).
- `js/audio.js`: power pickups are announced by name (e.g. "Fire").

Reset and state:
- `reset({ mode: 'endless' })` starts endless; plain `reset()` starts classic.
- `getState().endless` is null in classic. Fields: beam, bestChain, bestDistance, bottomRow, chain, chunks, distance, fire, glitchSpeed, glitchY, loadout, overflows, pickups, playTicks, power, topRow, viewTop, freezeGlitch.
- `getState().drones` is sorted by `id`: id, name, x, y, dir, state, target, speed.
- `pickups` (M18) lists only uncollected pickups on live rows.
- Initialise every field you add to a state object, or it stays `undefined` (M13 `distance` did).
