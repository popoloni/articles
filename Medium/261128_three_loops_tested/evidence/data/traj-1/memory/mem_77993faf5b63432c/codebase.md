# Codebase map (SPARK RUN)

- `index.html` loads scripts in order; `js/endless-data.js` must load BEFORE `js/sim.js`.
- `js/sim.js`: classic IIFE, no DOM, no wall-clock time. Holds MAZE, `reset(opts)`, tick logic, `debug` object, state snapshot, endless code. Grep names; line numbers drift.
  - `reset({mode:'endless'})` -> `gameMode:'endless'`, `endless` object (counter field is `overflows`). Classic -> `endless:null`. Classic maze is 29 rows.
  - Endless state lives in `s.endless`; module flag `ENDLESS` makes wrapping and tile lookup endless-aware (no column wrap in endless).
  - Endless constants: top of endless block (`ENDLESS_START=[13,-2]`, `ENDLESS_OVERLOAD=360`, `ENDLESS_GLITCH_START=6`).
  - Chunks: generated after every tick and reset with `mulberry32(seed + 1000)`; chunk 0 is template `S`; only added, never dropped.
- Drones (M15): endless drone functions (spawn, movement, wake, collisions) sit just before `endlessPlayingTick`. Classic drones (fixed 4) are separate.
  - Spawn from chunk markers `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper; row-major order, ids from 1.
  - `getState().drones` reports endless drones.
- Glitch (M14): `glitchTick`/`glitchKill` run at step (5) of the endless tick; `freezeGlitch` is in default flags and `setFlags`. M15 also edited the glitch-removal step, so re-run glitch checks after touching this area.
- `js/endless-data.js`: data only. `TEMPLATES` S, A–F, 16 rows x 27 chars, row 0 northernmost. Generate or verify with a script, never retype.
- `js/main.js`: `TEST_MODE` from `?test=1`. Every key of `sim.debug` is wrapped onto `SparkRun.debug`, so new `sim.debug` functions reach tests. Endless tile lookup is `SparkRun.endless.tileAt` (there is no `S.endlessTileAt`).
- Debug hooks (exact names): `clearDrones()` (endless only, no-op in classic), `spawnDrone(type, x, y, dir?)` returns id, `setDrone(id, …)`.
- `js/render.js`, `js/view3d.js` read `s.tiles` (stale in endless), `s.drones`, `s.bonus`, `s.player`. They do not draw endless tiles yet (planned M16).
