# SPARK RUN codebase (browser game, plain JS, no build step)

## Layout and wiring
- `index.html` loads scripts in this order: `endless.js`, `sim.js`, `audio.js`, `render.js`, `view3d.js`, `main.js` (all `defer`). `endless.js` must load BEFORE `sim.js`.
- `js/sim.js` (~1000+ lines): pure simulation, no DOM, no wall-clock time. Contains MAZE, `mulberry32`, `speedTable`, `modeSchedule`, `overloadDuration`, `releaseThresholds`, `bonusFor`, `wrapX`, `reset`, `step`, `playingTick`, `die`, `tileAt`, and the `debug` object (setters such as `setGlitch`, `setDrone`, `clearDrones` live on `debug`, not on state). Classic and endless share `reset`/`step`; endless state lives in `state.endless` (`gameMode: 'classic' | 'endless'`).
- Approx. `sim.js` lines (M15): `createSim` ~124, `removeCollectible` ~332, `newWorld` ~584, `endlessState()` ~868.
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11), chunk generator with `mulberry32` (spec 14.2), and a parser that turns drone markers into `.`. Drone markers in a chunk are `H` (hunter), `L` (lancer), `Z` (sleeper), `F` (faller), `W` (sweeper).
- `js/main.js`: builds `window.SparkRun`. The `debug` object is made by wrapping every key of `sim.debug` (`Object.keys(sim.debug).forEach(...)`, ~line 279). `SparkRun.reset`/`SparkRun.step` wrap `sim.reset`/`sim.step`. `endless: sim.endless` is exposed (~line 297).
- `js/render.js` (2D) and `js/view3d.js` (3D) read the state. view3d's loop over `s.tiles[r]` must be guarded: endless has `tiles = []`. 2D `drawDrone` (~l.162) looks up colour by `d.name`; unknown names do not throw (view3d falls back to a default colour).
- `js/audio.js`, `css/style.css`: no game logic.

## Spec anchors (SPEC.md)
- SPEC.md is ~73 KB; read it in offset/limit chunks, then only the section you need (M15 read ~l.700-830).
- Section 6: classic mode always keeps four drones.
- Section 11: acceptance criteria (AC-<milestone>.<n>, e.g. AC-14.3).
- Section 13.6: 3D automatic drawing (only while view is `3d`).
- Section 14: endless mode "OVERFLOW" (M13 onward). 14.1–14.6 glitch (M14). 14.2 generator, 14.5+ drone rules (M15), 14.7 loadout, 14.11 templates.

## Endless state facts (M13, verified)
- `reset({mode:'endless', seed, phase, loadout})`: gameMode 'endless', lives 1, level 1, bitsRemaining -1, Spark at (13,-2) facing up. Any other or missing `mode` gives classic.
- A classic `reset()` gives gameMode 'classic' and `endless: null`.
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated rows, and discarded rows.
- Chunks are generated on reset and after each tick while `topRow > player.y - 40`; each emits a `chunk` event.
- Column 13 has a wall at row -6, so Spark turning up stops at (13,-5).

## Drone facts (M15, verified)
- Each drone marker in a generated chunk spawns one drone centred on it, in row-major order, ids from 1. `spawnDrone` returns the id; `setDrone(id, ...)` works in endless mode; `clearDrones` exists (see pitfalls.md #1).
- Types: hunter, lancer, sleeper, faller, sweeper. Hunter and awake sleeper move at 6.5 and steer toward Spark's tile (spec steering rule, which the session calls the "7.5 rule").
- Sleepers wake at Manhattan distance <= 6 and sleep again beyond 12. Lancers are sighted along a clear row or column within 12 tiles and charge at 10 tiles/s; overload resets lancers.
- Drone rendering was deferred to M16 (2D and 3D only need to tolerate the new names).

## Glitch facts (M14, verified in sim; see milestones.md)
- Glitch logic is in `sim.js` (state, tick, contact death, row discarding, `bottomRow`). Glitch rendering is not yet done (M16 per the session's reading of the spec).
</content>
