# Codebase: SPARK RUN (plain browser JS, no build step)

Files (relative to working dir):
- `js/sim.js`: simulation; no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(...)`. `MAZE` near top. Endless engine (templates, `mulberry32`, `endlessTileAt`) ~line 58. `createSim(hooks)` ~line 265 holds state (`gameMode`, `endless`, `tiles`, `flags`, `drones`). Classic `reset()` ~line 288. Endless reset ~line 714-720. Classic drone init ~line 380; classic hunter return ~line 415. `var debug = {...}` ~line 1043.
- `js/main.js`: loop, input, HUD, overlay, 3D controls, test hook (`test=1`). Calls `SparkSim.create` ~line 54. Builds `SparkRun.debug` by wrapping every member of `sim.debug`. `SparkRun.endless.tileAt` ~line 298 calls `sim.endlessTileAt`.
- `js/render.js`: 2D canvas. Reads `maze`, `s.tiles`. Drone colour by `d.name` ~line 169; draws `s.drones` ~line 272. Renderers read only `name`, `x`, `y`.
- `js/view3d.js`: 3D view; its tile loop must tolerate empty tile arrays.
- `index.html`, `css/style.css`, `js/audio.js`: rarely touched by sim milestones.

Wiring rules:
- New test hook: add it to the `debug` object in `sim.js`. `main.js` picks it up automatically; adding it only in `main.js` does not work.
- State setters also go on `sim.debug` (`setPlayer`, `setGlitch`, `setDrone`; `freezeGlitch` lives in `s.flags`).
- Endless has no classic tiles (`s.tiles` empty). Classic-only paths in sim, render or 3D must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide (M15); glitch step `glitchStep()` ~line 790-810; `playTicks` increments; then generation.
- Glitch state is on the endless object (`glitchY`, `glitchSpeed`, `playTicks`). `glitchSpeed` is the effective rate including catch-up.
- `die(cause)` puts the cause string on the `death` event.
- Drones: see `drones.md`. Classic and endless drones both follow spec 7.5.
