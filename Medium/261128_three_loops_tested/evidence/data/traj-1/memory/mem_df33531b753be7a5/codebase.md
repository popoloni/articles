# Codebase map (SPARK RUN)

- `index.html`: `js/endless-data.js` must load BEFORE `js/sim.js`. HUD includes `#hud-chain` and a distance item; both hidden in classic, shown in endless.
- `js/sim.js` (classic IIFE, no DOM, no wall-clock time): MAZE, `reset(opts)`, tick logic, `debug` object, state snapshot, endless code. Grep names; line numbers drift.
  - `reset({mode:'endless'})` -> `gameMode:'endless'` and `endless` object (counter is `overflows`). Classic -> `endless:null`. Classic maze is 29 rows.
  - Endless state in `s.endless`: `chain`, `bestChain`, `distance`, `bestDistance`, `pickups` (`{x,y,type}`), `loadout`, `lastTX/lastTY`. `overflowNow()` resets `chain` and emits `overflow`.
  - Endless tile lookup `etileAt(x,y)`: null when not endless, out of columns, y>0, or in a discarded row (below `glitchY + 2`).
  - `eatBit(tx,ty)` raises chain, updates `bestChain`, scores, clears tile. `endlessEat()` runs on tile change.
  - `endlessPlayingTick()` order: `updateSpark` -> `endlessEat` -> `endlessDronesTick` -> `endlessCollisions` -> ...; glitch at step (5).
  - `collectPower` handles pickups (collected since M20; older `P` comments are stale).
  - Chunks: generated after each tick, `mulberry32(seed + 1000)`, chunk 0 = template `S`, only added. Generation keeps `topRow <= player.y − 40`.
- Drones: endless drone functions sit just before `endlessPlayingTick`; classic drones (fixed 4) are separate. Spawn from chunk markers `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper; ids from 1 in row-major order. `getState().drones` reports endless drones.
- Glitch (M14): `glitchTick`/`glitchKill` at step (5); `freezeGlitch` is in default flags and `setFlags`. M15 edited glitch removal, so re-run glitch checks after touching it.
- `js/endless-data.js`: data only. `TEMPLATES` S, A–F, 16 rows x 27 chars, row 0 northernmost. Generate or verify by script, never retype. A Node harness must set `window.SparkEndlessData` before loading `sim.js`.
- `js/main.js`: `TEST_MODE` from `?test=1`. Every `sim.debug` key is wrapped onto `SparkRun.debug` (about line 316). Endless tile lookup is `SparkRun.endless.tileAt` (not `S.endlessTileAt`). `SparkRun.reset` also snaps the 3D view.
- Debug hooks (exact): `clearDrones()`, `spawnDrone(type,x,y,dir?)` returns id, `setDrone(id,…)`, `setChain(n)` (endless only; raises `bestChain`). Power-ups were driven via a debug hook in M20; grep `debug` in `sim.js` for its name.
- `js/render.js` (2D): endless branch with `viewTop = player.y − 20`; tiles via `tileAt`; every pixel below the glitch front is red noise. Wall outline code is shared with classic.
- `js/view3d.js` (3D): endless camera target `(13, 30, pz − 6)`, pitch π/2, fov 50. Drones of all five types; asleep sleepers `#475569`. Glitch is a quad at `Z = glitchY`, `#ef4444`. Spark not drawn in `first` mode.
