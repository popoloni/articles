# SPARK RUN codebase (workspace root)

- `SPEC.md`: read-only. Criteria in §11. Endless mode is §14 (milestones M13–M20, headed `### M15 — ...`; grep the heading).
- `index.html`: scripts load with `defer`. `js/endless.js` loads before `js/sim.js`.
- `js/sim.js`: IIFE, no DOM, no wall clock. `PHASES` (~61), `updateSpark` (~418, `nextDir` steering shared by both modes), `updateDrone` (~460, classic movement reused by endless), `s.drones` set in reset (~260), `input` (~846), `getState` (~911).
- Title keys (`input`): Enter/Space start classic; `KeyE` starts endless (M19: seed 1, default loadout, phase `ready`).
- Phase loop (~1085): `playing` calls `endlessPlayingTick` when `s.gameMode === 'endless'`, else `playingTick`.
- `endlessPlayingTick` (~670) follows §14.4 order: Spark move and collect, glitch move and contact (~690), drones, overload timer.
- Endless helpers: `endlessTile` (~189), `breakChain` (~79), `addChunk`, `updateDistance`, `endlessEat`. `newEndless` holds the drone id counter (starts at 1 per game). `addChunk` spawns on markers `H`, `L`, `Z`, `F`, `W` in row-major order.
- `sim.debug`: `setDrone(id, …)`, `clearDrones`, `spawnDrone(type, x, y, dir?)` (returns id), `setGlitch`, `freezeGlitch`, `setChain`. Each must be a no-op in classic mode, emit no events and change no score.
- `js/endless.js`: 7 chunk templates S, A–F (27×16, §14.11), seeded generator, loadout rules. Pure data.
- `js/main.js`: loop, input, HUD, overlay, announcer (`#announcer`). `TEST_MODE` on with `test=1`. `window.SparkRun` (~280) exposes `reset`, `step`, `getState`, `debug` (wraps every `sim.debug` key), `endless.tileAt`. M19 wiring: title and game-over text, announcer, best-distance load/save (save from `updateHud`).
- `js/render.js` (~255+) and `js/view3d.js` (~150+) iterate `s.drones`. Endless drone names are missing from classic colour tables, so guard them.

State:
- `reset({ mode: 'endless' })` starts endless; plain `reset()` starts classic.
- `getState().endless` is null in classic. `bestDistance` lives there, not at top level.
- `getState().drones` is sorted by `id`.
- Initialise every new state field, or it stays `undefined` (M13 `distance` did).
