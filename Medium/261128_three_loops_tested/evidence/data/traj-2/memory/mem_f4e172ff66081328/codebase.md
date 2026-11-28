# SPARK RUN codebase (plain JS, no build step)

## Layout and wiring
- `index.html` loads (all `defer`): `endless.js`, `sim.js`, `audio.js`, `render.js`, `view3d.js`, `main.js`. `endless.js` must load BEFORE `sim.js`.
- `js/sim.js`: pure simulation, no DOM, no wall-clock. `tileAt`, `reset` (~l.950-1110; sets `s.score`, `s.flags` `{invulnerable, freezeDrones, freezeGlitch}` ~l.1105), `die` (~l.555), `emit` (~l.166; pushes to `s.events` and keeps only the last 50), `removeDrone` (~l.739), `endlessEat`, `endlessState()` (~l.1031-1200), `tickOnce` (~l.1045), title-phase key handling, `debug` object (~l.1102). `getState()` returns `highScore` and `events`.
- `sim.js` `create(hooks)` (~l.127): UI moments go out through hooks (`onOverflow`, `onPowerup`, `onTick`), never the DOM.
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11; `P` = pickup), generator (`mulberry32`, 14.2), parser. Drone markers: `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper (`ENDLESS_TYPE` ~l.54, `ENDLESS_DIR` ~l.55).
- `js/main.js`: builds `window.SparkRun`. `announce(text)` (~l.29) writes `#announcer`; hooks object passed to the sim (~l.55); `debug` wraps `sim.debug` keys (~l.291) at load; `reset`/`step` wrappers (~l.294–301). Owns input, HUD, overlays, localStorage. `SparkRun.testMode` marks test mode.
- `js/render.js` (2D) and `js/view3d.js` (3D), both rewritten in M16. `SparkRun.view3d.render()` is callable from tests. 2D endless `viewTop = player.y - 20`; 3D camera `(13, 30, pz - 6)`; glitch `#ef4444`; pickups drawn via `addSprite` at height 0.3. Unknown drone names must not throw.
- `index.html` HUD: `#announcer`, `#hud-chain`, `#hud-distance`, `#dpad`.

## Mechanics
- Power-ups (M18, spec l.586): pickup type = `loadout[(j + k) % 3]` (spec 14.7). Stepping on `P` collects it, before the countdown. 360-tick timer counts only in `playing`. Laser `beam` up to 12 tiles (last at y=-5). Freeze = drone speed x0.25.

## Debug surface (`window.SparkRun.debug`)
- `sim.debug`: `setPlayer(tx, ty, dir)`, `setChain`, `setGlitch`, `setDrone`, `spawnDrone(typeName)`, `clearDrones`, `givePower`. Keys missing from `sim.debug` at load are missing from `SparkRun.debug`.
- `spawnDrone` takes full names (`hunter`, `lancer`, `sleeper`, `faller`, `sweeper`), not letters.
- `SparkRun.step(n)` and `SparkRun.reset` are the public tick and reset entry points.

## Persistence and shell (M19, spec l.596)
- localStorage keys: `sparkrun.bestDistance` (distance), `sparkrun.highScore`, `sparkrun.muted` (`'1'`/`'0'`). `main.js` accepts only plain non-negative integer strings for scores/distance, ignores others, saves when it rises and on endless `gameOver`.
- Title: `E` starts endless (`reset({mode:'endless', seed, phase:'ready'})`); Enter/Space start classic.

## Spec anchors (SPEC.md ~73 KB, SDD v1.2, milestones M13–M20)
- Read in offset/limit chunks. Approx.: classic chain ~l.255; M16 ~l.569; M18 ~l.586; M19 ~l.596; AC-12.5 ~l.538 (static: no `Math.random`, `eval`, `new Function`, `http(s)://`); AC-14.5 ~l.556; section 11 (criteria) ~l.384; section 13 (3D) ~l.617; section 14 (endless) ~l.694.
- Section 6: classic keeps four drones. Section 11: criteria `AC-<m>.<n>`.

## Endless facts
- `reset({mode:'endless', ...})`: lives 1, level 1, Spark at (13,-2) facing up. Other mode = classic. `reset` leaves `phase` `'ready'`; harnesses set `'playing'`.
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated or discarded rows. Endless has `tiles = []`.
- Column 13 wall at row -6: Spark turning up stops at (13,-5). Endless rows have no empty tiles near the start; chain-break tests set tiles directly in row arrays.
- Hunter and awake sleeper move at 6.5 toward Spark. Sleepers wake at Manhattan distance <= 6, sleep beyond 12. Lancers sight within 12 and charge at 10 tiles/s.
- Endless soak (M20): with the glitch held still and input biased north, 20,000 ticks ran with `topRow <= player.y - 40` and no invariant violations.
