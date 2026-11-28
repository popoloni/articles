# Codebase: SPARK RUN (plain browser JS, no build step)

Files (relative to working dir):
- `index.html`, `css/style.css`: page shell and styles. Rarely needed for sim milestones.
- `js/sim.js`: simulation, no DOM and no wall-clock time. IIFE exposing `window.SparkSim.create(...)`. Classic `MAZE` constant lives here. `createSim(hooks)` (~line 265) holds state (`gameMode`, `endless`, tiles, `flags`). Endless engine (templates, `mulberry32` generation, `endlessTileAt`) sits near the top (~line 58); classic tick code comes after it. Classic `reset()` sets `gameMode: 'classic'`, `endless: null` (~line 288). Endless reset state is near ~line 714-720.
- `js/main.js`: page shell. Real-time loop, input, HUD, overlay, 3D controls, and the test hook. Calls `SparkSim.create` (~line 54). The test hook (active when URL has `test=1`) builds `SparkRun.debug` by wrapping every member of `sim.debug`. `SparkRun.endless.tileAt` is set (~line 298) and calls `sim.endlessTileAt(x, y)`.
- `js/render.js`: 2D canvas renderer. Reads `maze` and `s.tiles`.
- `js/view3d.js`: 3D view. Has a tile loop that must tolerate empty tile arrays.
- `js/audio.js`: sound, not usually touched by sim milestones.

Wiring rules:
- To expose a new test hook, add it to the `debug` object inside `sim.js` (`var debug = {...}`, ~line 1043). `main.js` picks it up automatically. Adding it only in `main.js` does not work.
- `sim.debug` is also the place for state setters (`setPlayer`, `setGlitch`, a `freezeGlitch` flag in `s.flags`). Add setters there.
- Endless mode has no classic tile array (`s.tiles` is empty). Any classic-only path (`eatBits`, tile loops in render or 3D) must branch on `gameMode`.
- Endless tick order: Spark moves and collects, then the glitch step (`glitchStep()`, ~line 790-810), then `playTicks` increments. Generation runs after the tick.
- Glitch state lives on the endless object (`glitchY`, `glitchSpeed`, `playTicks`). `glitchSpeed` is the effective per-tick rate, including the catch-up multiplier.
- `die(cause)` takes a cause string and puts it on the `death` event.
</content>
