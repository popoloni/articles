# Codebase map (SPARK RUN)

- `index.html` loads scripts in order; `js/endless-data.js` must load BEFORE `js/sim.js`. Holds the HUD elements, including `#hud-chain` and a distance item (M16); both are hidden in classic and shown in endless.
- `js/sim.js`: classic IIFE, no DOM, no wall-clock time. Holds MAZE, `reset(opts)`, tick logic, `debug` object, state snapshot, endless code. Grep names; line numbers drift.
  - `reset({mode:'endless'})` -> `gameMode:'endless'`, `endless` object (counter field is `overflows`). Classic -> `endless:null`. Classic maze is 29 rows.
  - Endless state lives in `s.endless`; module flag `ENDLESS` makes wrapping and tile lookup endless-aware (no column wrap in endless).
  - Endless fields include `chain`, `bestChain`, `distance`, `bestDistance`. `overflowNow()` resets `chain` to 0 and emits `overflow`.
  - Endless constants: top of endless block (`ENDLESS_START=[13,-2]`, `ENDLESS_OVERLOAD=360`, `ENDLESS_GLITCH_START=6`).
  - Chunks: generated after every tick and reset with `mulberry32(seed + 1000)`; chunk 0 is template `S`; only added, never dropped.
  - Power-up pickups `P` were not collected as of M16 (comment in sim.js).
- Drones (M15): endless drone functions (spawn, movement, wake, collisions) sit just before `endlessPlayingTick`. Classic drones (fixed 4) are separate.
  - Spawn from chunk markers `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper; row-major order, ids from 1.
  - `getState().drones` reports endless drones.
- Glitch (M14): `glitchTick`/`glitchKill` run at step (5) of the endless tick; `freezeGlitch` is in default flags and `setFlags`. M15 also edited the glitch-removal step, so re-run glitch checks after touching this area.
- `js/endless-data.js`: data only. `TEMPLATES` S, A–F, 16 rows x 27 chars, row 0 northernmost. Generate or verify with a script, never retype.
- `js/main.js`: `TEST_MODE` from `?test=1`. Every key of `sim.debug` is wrapped onto `SparkRun.debug`. Endless tile lookup is `SparkRun.endless.tileAt` (there is no `S.endlessTileAt`). Main passes the endless tile lookup to both renderers and drives the chain/distance HUD from endless state.
- Debug hooks (exact names): `clearDrones()` (endless only, no-op in classic), `spawnDrone(type, x, y, dir?)` returns id, `setDrone(id, …)`, `setChain(n)` (M16; endless only, sets `chain` to max(0, floor(n)) and raises `bestChain`).
- `js/render.js` (2D, M16): endless branch with `viewTop = player.y − 20`; tiles read through `tileAt`; walls, bits, cores, drones and Spark placed by world row; every pixel below the glitch front is overwritten with red noise. The wall-outline code is shared with classic's cached walls.
- `js/view3d.js` (3D, M16): endless `top` camera target `(13, 30, pz − 6)`, pitch π/2, fov 50. Endless walls, bits, cores and pickups drawn within 30 rows of the camera. Drone colours cover all five types; asleep sleepers `#475569`. Glitch is a quad at `Z = glitchY` in `#ef4444`, sorted by centre. Spark is not drawn in `first` mode.
