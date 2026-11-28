# SPARK RUN codebase (workspace root)

- `SPEC.md`: read-only, ~73 KB, read in line ranges. Classic acceptance criteria are in §11. Endless mode is §14; each milestone has a heading `### M<n> — <title>` (M13–M20). Grep the heading for your milestone.
- Line numbers drift between milestones. Grep the function name before editing.
- `index.html`: scripts load with `defer`. `js/endless.js` must load before `js/sim.js`. HUD elements live here (M16 added `#hud-chain` and `#hud-distance`).
- `css/style.css`: `.hud`, `.hud-item` (sets `display:flex`), `.overlay[hidden]{display:none}`.

`js/sim.js` (~1050+ lines): IIFE, no DOM, no wall clock.
- Core: `MAZE` (~102), `mulberry32`, `createSim` (~123), `tickOnce` (~750), `reset` (~796), `step` (~839), `input` (~846), `getState` (~911–1100 range), `window.SparkSim`.
- Classic drones: `NAMES`, `START`, `DOCK_CENTRE`, `droneSpeed`, `updateDrone` (~460). `s.drones` is set in reset (~260). Endless drones reuse this movement code.
- Endless: `resetEndlessPositions`, `endlessTile` (~189), `tileAt`, `breakChain` (~79), `updateSpark`, `endlessEat`, `updateDistance`, `addChunk`, `tileXOf`/`tileYOf`, `copyEntity` (~1066), `endlessState()` (~1072, builds the `endless` block of `getState`), `endlessTileAt` (~1231, test hook).
- `endlessPlayingTick` (~670) follows §14.4 order: Spark move and collect, glitch move and contact (~690), drones, overload timer.
- Drone ids: `newEndless` holds the id counter (starts at 1 per game). `addChunk` spawns a drone on each marker `H`, `L`, `Z`, `F`, `W` in row-major order. Types: sweeper, hunter, faller, lancer, sleeper.
- `sim.debug` (end of sim.js, ~1160–1200): `setDrone(id, …)`, `clearDrones`, `spawnDrone(type, tx, ty, dir?)` (returns id), `setGlitch`, `freezeGlitch`, `setChain`, `setFlags({invulnerable, freezeDrones, freezeGlitch})`. Every hook must be a no-op in classic mode, emit no events and change no score.

`js/endless.js`: 7 chunk templates S and A–F (27×16, §14.11), seeded generator, loadout rules. Pure data and functions.

`js/render.js` (2D): one tile-walking loop serves classic and endless (M16). Endless view uses `viewTop = player.y − 20`. Endless drone names need colour guards because the classic colour tables lack them.

`js/view3d.js` (3D, canvas 2D): camera modes `chase`, `first`, `top`. Iterates `s.drones`; same colour guard applies.

`js/main.js`: loop, input, HUD, overlay, 3D controls. `TEST_MODE` is on with `test=1`. `window.SparkRun` (~280) exposes `reset`, `step`, `getState`, `debug` (wraps every `sim.debug` key, so new hooks appear automatically) and `endless.tileAt`.

Reset and state:
- `reset({ mode: 'endless' })` starts endless. Plain `reset()` starts classic.
- `getState()` returns `gameMode` and an `endless` object (null in classic). Its fields: beam, bestChain, bestDistance, bottomRow, chain, chunks, distance, fire, glitchSpeed, glitchY, loadout, overflows, pickups, playTicks, power, topRow, viewTop, freezeGlitch.
- `getState().drones` is sorted by `id` and has id, name, x, y, dir, state, target, speed.
- Initialise every field you add to a state object, or it stays `undefined` (M13 `distance` did).
