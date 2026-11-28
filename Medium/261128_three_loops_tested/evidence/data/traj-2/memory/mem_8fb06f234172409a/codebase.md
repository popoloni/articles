# SPARK RUN codebase (browser game, plain JS, no build step)

## Layout and wiring
- `index.html` loads the scripts. `js/endless.js` must load BEFORE `js/sim.js` (added in M13).
- `js/sim.js` (~800+ lines): pure simulation, no DOM, no wall-clock time. Contains MAZE, `mulberry32`, `speedTable`, `modeSchedule`, `reset`, `step`, `tileAt`, and the `debug` object. Classic and endless share `reset`/`step`; endless state lives in `state.endless` (`gameMode: 'classic' | 'endless'`).
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11), chunk generator with `mulberry32` (spec 14.2), and a parser that turns drone markers into `.`.
- `js/main.js`: builds `window.SparkRun`. The `debug` object is made by wrapping every key of `sim.debug` (`Object.keys(sim.debug).forEach(...)`, ~line 278). `SparkRun.reset`/`SparkRun.step` wrap `sim.reset`/`sim.step`. `endless: sim.endless` is exposed (~line 297).
- `js/render.js` (2D) and `js/view3d.js` (3D) read the state. view3d's loop over `s.tiles[r]` must be guarded: endless has `tiles = []`.
- `js/audio.js`, `css/style.css`: no game logic.

## Spec anchors (SPEC.md, sections read so far)
- Section 6: classic mode always keeps four drones.
- Section 11: acceptance criteria (AC-<milestone>.<n>, e.g. AC-13.4).
- Section 14: endless mode "OVERFLOW" (M13 onward). 14.2 generator, 14.11 templates.
- SPEC.md is ~73 KB; read it in offset/limit chunks, then only the section you need.

## Endless state facts (M13, verified)
- `reset({mode:'endless', seed, phase, loadout})`: gameMode 'endless', lives 1, level 1, bitsRemaining -1, Spark at (13,-2) facing up.
- A classic `reset()` gives gameMode 'classic' and `endless: null`.
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated rows, and discarded rows.
- Chunks are generated on reset and after each tick while `topRow > player.y - 40`; each emits a `chunk` event.
- Column 13 has a wall at row -6, so Spark turning up stops at (13,-5).
