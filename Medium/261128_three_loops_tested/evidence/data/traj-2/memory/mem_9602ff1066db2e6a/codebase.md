# Codebase: SPARK RUN (plain browser JS, no build step)

Files (relative to working dir):
- `index.html`, `css/style.css`: page shell and styles. Rarely needed for sim milestones.
- `js/sim.js`: simulation, no DOM and no wall-clock time. IIFE exposing `window.SparkSim.create(...)`. Classic `MAZE` constant lives here. `createSim` holds state (`gameMode`, `endless`, tiles). Endless engine (templates, `mulberry32` generation, `endlessTileAt`) sits near the top (~line 58); classic tick code comes after it. Classic `reset()` sets `gameMode: 'classic'`, `endless: null` (~line 288).
- `js/main.js`: page shell. Real-time loop, input, HUD, overlay, 3D controls, and the test hook. Calls `SparkSim.create` (~line 54). The test hook (active when URL has `test=1`) builds `SparkRun.debug` by wrapping every member of `sim.debug`. `SparkRun.endless.tileAt` is set (~line 298) and calls `sim.endlessTileAt(x, y)`.
- `js/render.js`: 2D canvas renderer. Reads `maze` and `s.tiles`.
- `js/view3d.js`: 3D view. Has a tile loop that must tolerate empty tile arrays.
- `js/audio.js`: sound, not usually touched by sim milestones.

Wiring rules:
- To expose a new test hook, add it to the `debug` object inside `sim.js`. `main.js` picks it up automatically. Adding it only in `main.js` does not work.
- Endless mode has no classic tile array (`s.tiles` is empty). Any classic-only path (`eatBits`, tile loops in render or 3D) must branch on `gameMode`.
