# Codebase map (SPARK RUN, browser game, plain JS, no build step)

Paths are relative to the project root (the folder containing SPEC.md, index.html, js/, css/).

- `index.html` (~42 lines): loads the scripts in `js/`. Serves from `file://`; test mode is `?test=1`.
- `js/sim.js` (~800 lines): pure simulation, no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(...)`.
  - Sim object has `reset(opts)`, `step(input)`, `getState()`, and a `debug` object (`setPlayer`, `eatBits`, `clearDrones`, ...).
  - Classic maze: `MAZE` template. Endless mode (SPEC §14): `reset({mode:'endless', seed, ...})`, chunk templates `S, A–F`, chunk generation after each tick, `tileAt`, Spark eating/chain logic before the tick section.
- `js/main.js` (~343 lines): page shell. Real-time loop, input, HUD, overlay, camera controls, and the test hook.
  - It builds `SparkRun.debug` by copying from `sim.debug`. **Any debug method the test harness calls must exist on `sim.debug` first, or it is undefined on `SparkRun.debug`.**
  - It also exposes `SparkRun.endless` (e.g. `tileAt`).
- `js/render.js` (~280 lines): 2D renderer. Reads `s.tiles[r][c]` directly (around lines 231–272).
- `js/view3d.js` (~217 lines): 3D renderer. Its `render()` path reads `s.tiles` directly, and `step()` calls it without a try.
- `js/audio.js` (~59 lines), `css/style.css` (~147 lines).

Gotchas:
- In endless mode `s.tiles` is empty, so any renderer reading `s.tiles[r][c]` throws. Guard reads (null-check or use `SparkRun.endless.tileAt`) in both `render.js` and `view3d.js`.
- Scripts are IIFEs with `'use strict'`; there are no module exports to import from Node. To test in Node, read the file and `eval` it with `global.window = {}`, then use `window.SparkSim.create({})`.
