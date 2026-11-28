# SPARK RUN codebase (plain JS, no build step)

## Layout and wiring
- `index.html` loads (all `defer`): `endless.js`, `sim.js`, `audio.js`, `render.js`, `view3d.js`, `main.js`. `endless.js` must load BEFORE `sim.js`.
- `js/sim.js`: pure simulation, no DOM, no wall-clock. Holds `tileAt`, `reset` (~l.950), `step`, `die`, `emit(type, details)` (~l.166), `removeDrone` (~l.739), `eCollide` (~l.847, Spark-drone contacts), `endlessState()` (~l.1031), and the `debug` object (~l.1102).
- `sim.js` `create(hooks)` (~l.127): `hooks = hooks || {}`. The sim reports UI-relevant moments by calling hooks (e.g. `onOverflow`), not the DOM.
- `emit()` only pushes to `s.events`. Nothing in the UI reads events, so any on-screen reaction needs a hook plus wiring in `main.js`.
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11), chunk generator (`mulberry32`, 14.2), parser. Drone markers: `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper (`ENDLESS_TYPE` in sim.js ~l.54; `ENDLESS_DIR` ~l.55 gives each type's start heading).
- `js/main.js`: builds `window.SparkRun`. `announce(text)` (~l.29) writes to `#announcer`. It builds the hooks object passed to the sim. `debug` wraps `sim.debug` keys (~l.291) at load time, so only keys present then are exposed. `reset`/`step` wrap the sim (~l.294–301). `getState` and `endless` are exposed. Passes `tileAt` to the renderers.
- `js/render.js` (2D, rewritten whole in M16): endless view scrolls to `viewTop = player.y - 20`; glitch rows south of the front are red. `drawDrone` colours by `d.name`; unknown names must not throw.
- `js/view3d.js` (3D, rewritten whole in M16): endless camera `(13, 30, pz - 6)`, fov 50; draws live rows within 30 of the camera; glitch is a `#ef4444` quad; `first` mode hides Spark.
- `index.html` HUD: `#announcer`, `#hud-chain`, `#hud-distance`. CSS `[hidden]` is `!important`, so the `hidden` attribute works.

## Debug surface (`window.SparkRun.debug`)
- `sim.debug` has: `setPlayer(tx, ty, dir)`, `setChain`, `setGlitch`, `setDrone`, `spawnDrone(typeName)`, `clearDrones`.
- `spawnDrone` takes full type names (`hunter`, `lancer`, `sleeper`, `faller`, `sweeper`), not the letter markers.
- `setPlayer` rounds `tx`/`ty`. In endless it does not wrap x.

## Spec anchors (SPEC.md, ~73 KB)
- Read in offset/limit chunks. Approx. lines: classic chain and overload rules ~l.255–262; `### M16 — Endless views` ~l.569 (before section 13); section 13 (3D) ~l.617; section 14 (endless) ~l.694.
- Section 6: classic keeps four drones. Section 11: acceptance criteria `AC-<m>.<n>`.
- Section 14: 14.1–14.6 glitch, 14.2 generator, 14.5+ drone rules, 14.7 loadout, 14.11 templates.

## Endless facts
- `reset({mode:'endless', seed, phase?})`: lives 1, level 1, Spark at (13,-2) facing up. Missing or other `mode` gives classic (`endless: null`). `reset` leaves `phase` at `'ready'`; set `phase:'playing'` in harnesses.
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated rows, and discarded rows.
- Chunks generate on reset and each tick while `topRow > player.y - 40`.
- Column 13 has a wall at row -6, so Spark turning up stops at (13,-5).
- Endless rows hold only bits and walls near the start (no empty tiles). A chain-break test needs tiles set directly in the row arrays.
- Drone markers spawn one drone each, ids from 1. Hunter and awake sleeper move at 6.5 and steer toward Spark. Sleepers wake at Manhattan distance <= 6 and sleep beyond 12. Lancers are sighted within 12 along a clear line and charge at 10 tiles/s.
- Chain logic (bit value, break on entry, 256 trigger, `bestChain`) is already in `sim.js` (M17 found it there).
- Glitch logic is in `sim.js`; its rendering was added in M16.
