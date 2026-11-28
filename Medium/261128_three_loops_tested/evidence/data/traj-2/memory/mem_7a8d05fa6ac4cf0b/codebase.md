# SPARK RUN codebase (plain JS, no build step)

## Layout and wiring
- `index.html` loads (all `defer`): `endless.js`, `sim.js`, `audio.js`, `render.js`, `view3d.js`, `main.js`. `endless.js` must load BEFORE `sim.js`.
- `js/sim.js`: pure simulation, no DOM, no wall-clock. Holds `tileAt`, `reset`, `step`, `playingTick`, `die`, `endlessState()` (~l.1031 in M16), and the `debug` object (`setGlitch`, `setDrone`, `spawnDrone`, `clearDrones` live on `debug`). Classic and endless share `reset`/`step`; endless data is in `state.endless`; `gameMode` is `'classic' | 'endless'`.
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11), chunk generator (`mulberry32`, 14.2), parser. Drone markers: `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper.
- `js/main.js`: builds `window.SparkRun`. `debug` wraps every key of `sim.debug` (~l.279). `reset`/`step` wrap the sim. `getState` (~l.296) and `endless` (~l.297) are exposed. Passes `tileAt` to the renderers.
- `js/render.js` (2D, rewritten whole in M16): endless view scrolls to `viewTop = player.y - 20`; glitch rows south of the front are red. `drawDrone` colours by `d.name`; unknown names must not throw.
- `js/view3d.js` (3D, rewritten whole in M16): endless camera `(13, 30, pz - 6)`, fov 50; draws live rows within 30 of the camera; glitch is a `#ef4444` quad; `first` mode hides Spark.
- `index.html` HUD: `#hud-chain` and `#hud-distance` (M16). CSS `[hidden]` is `!important`, so the `hidden` attribute works.

## Spec anchors (SPEC.md, ~73 KB)
- Read in offset/limit chunks. Approx. lines: `### M16 — Endless views` ~l.569 (before section 13); section 13 (3D) ~l.617; section 14 (endless) ~l.694.
- Section 6: classic keeps four drones. Section 11: acceptance criteria `AC-<m>.<n>`.
- Section 14: 14.1–14.6 glitch, 14.2 generator, 14.5+ drone rules, 14.7 loadout, 14.11 templates.

## Endless facts
- `reset({mode:'endless', ...})`: lives 1, level 1, Spark at (13,-2) facing up. Missing or other `mode` gives classic (`endless: null`).
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated rows, and discarded rows.
- Chunks generate on reset and each tick while `topRow > player.y - 40`.
- Column 13 has a wall at row -6, so Spark turning up stops at (13,-5).
- Drone markers spawn one drone each, ids from 1. Hunter and awake sleeper move at 6.5 and steer toward Spark. Sleepers wake at Manhattan distance <= 6 and sleep beyond 12. Lancers are sighted within 12 along a clear line and charge at 10 tiles/s.
- Glitch logic is in `sim.js`; its rendering was added in M16.
