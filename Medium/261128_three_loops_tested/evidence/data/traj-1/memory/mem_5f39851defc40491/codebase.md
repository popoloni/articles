# SPARK RUN codebase (workspace root)

- `SPEC.md`: read-only, ~73 KB, read in ranges. Acceptance criteria in §11. Endless mode is §14 (milestones M13–M20, headed `### M15 — ...`; grep the heading).
- `index.html`: scripts load with `defer`. `js/endless.js` must load before `js/sim.js`. Contains `#announcer` (ARIA text written by `announce()` in main.js).
- `js/sim.js` (~1050+ lines): IIFE, no DOM, no wall clock. `MAZE` (~102), `mulberry32`, `createSim` (~123, takes `hooks`), `tickOnce` (~750), `reset` (~796), `step` (~839), `input` (~846), `getState` (~911), `window.SparkSim`.
- Classic drones: `NAMES`, `START`, `DOCK_CENTRE`, `droneSpeed`, `updateDrone` (~460); `s.drones` set in reset (~260). Endless drones reuse this movement code.
- Endless in sim.js: `resetEndlessPositions`, `endlessTile` (~189), `updateSpark`, `endlessEat`, `overflow` (M17, called from `endlessEat`), `updateDistance`, `addChunk`, `breakChain` (~79), `emit` (~157), `sfx` (~163), `addScore` (~177), `tileYOf`/`tileXOf`.
- `endlessPlayingTick` (~670) runs §14.4 order: Spark move and collect, glitch move and contact (~690), drones, overload timer.
- M15 endless drones: `newEndless` holds the drone id counter (starts at 1 per game). `addChunk` spawns a drone on each marker `H`, `L`, `Z`, `F`, `W` in row-major order. Types: sweeper, hunter, faller, lancer, sleeper.
- `sim.debug` (end of sim.js): `setDrone(id, …)`, `clearDrones`, `spawnDrone(type, tileX, tileY, dir?)` (returns id), `setGlitch`, `freezeGlitch`, `setChain`. Every hook must be a no-op in classic mode, emit no events and change no score.
- Hook wiring (M17): `createSim(hooks)` takes an optional `hooks.onAnnounce(text)`. `js/main.js` passes it in and routes it to its own `announce()`. Use this path for any new on-screen message from the sim; the sim itself has no DOM.
- `js/endless.js`: 7 chunk templates S, A–F (27×16, §14.11), seeded generator, loadout rules. Pure data and functions.
- `js/main.js`: loop, input, HUD, overlay, 3D controls. `TEST_MODE` on with `test=1`. `window.SparkRun` (~280): `reset`, `step`, `getState`, `debug` (built by wrapping every `sim.debug` key, so new hooks are exposed automatically), `endless.tileAt`.
- `js/render.js` (drone draw ~255+) and `js/view3d.js` (~150+) iterate `s.drones`. Endless drone names are missing from the classic colour tables, so their draw code needs guards (M15 added them).
- `js/audio.js`: audio.

Reset and state:
- `reset({ mode: 'endless' })` starts endless; plain `reset()` starts classic.
- `getState()` returns `gameMode` and an `endless` object (null in classic). Its 17 M13 fields: beam, bestChain, bestDistance, bottomRow, chain, chunks, distance, fire, glitchSpeed, glitchY, loadout, overflows, pickups, playTicks, power, topRow, viewTop. M14 added `freezeGlitch` (set in `reset` and `setFlags`). M17 uses `overflows` and `chain`.
- `getState().drones` (M15) is sorted by `id`, with id, name, x, y, dir, state, target, speed.
- Initialise every field you add to a state object, or it stays `undefined` (M13 `distance` did).
