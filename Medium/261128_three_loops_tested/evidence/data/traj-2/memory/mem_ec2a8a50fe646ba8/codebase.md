# Codebase: SPARK RUN (plain browser JS, no build step)

Files (relative to working dir):
- `js/sim.js`: simulation; no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(...)`. `MAZE` near top. Endless engine (templates, `mulberry32`, `endlessTileAt`) ~line 58. `createSim(hooks)` ~line 265 holds state (`gameMode`, `endless`, `tiles`, `flags`, `drones`). Classic `reset()` ~line 288. Endless reset ~line 714-720. `hooks.onTick` ~line 1140. `var debug = {...}` ~line 1276 (line numbers shift).
- `debug` members: `setPlayer` ~1277, `setDrone` ~1291 (classic by name, endless by id), `setGlitch` ~1351, `spawnDrone`, `setMode`, `clearDrones`, `eatBits`, `setScore`, `setFlags`, `setChain` (M16), `kill`.
- `js/main.js`: loop, input, HUD, overlay, 3D controls, test hook (`?test=1`). Calls `SparkSim.create` ~line 54. Builds `SparkRun.debug` by wrapping every member of `sim.debug`. `SparkRun.endless.tileAt` ~line 298.
- `js/render.js`: 2D canvas. Endless view top (`curTop`) ~line 277 is `player.y - 20`. `cy(y)` ~line 131 maps world rows to pixels. Drone colour by `d.name` ~line 169.
- `js/view3d.js`: 3D view. Tile loop must tolerate empty tile arrays. Endless has its own wall/tile scan and glitch quad; Spark is not drawn in the `first` camera (M16).
- `index.html`: HUD items `#hud-chain` and `#hud-distance` (M16), hidden until endless.
- `css/style.css`, `js/audio.js`: rarely touched.

Wiring rules:
- New test hook: add it to `debug` in `sim.js`. `main.js` wraps it automatically; adding it only in `main.js` does not work.
- State setters also go on `sim.debug`. `freezeGlitch` lives in `s.flags`.
- Endless has no classic tiles (`s.tiles` empty). Classic-only paths in sim, render or 3D must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide (M15); `glitchStep()` ~line 790-810; `playTicks` increments; then generation.
- Glitch state is on the endless object (`glitchY`, `glitchSpeed`, `playTicks`). `glitchSpeed` is the effective rate including catch-up.
- `die(cause)` puts the cause string on the `death` event.
- M16 needed no sim logic change beyond the hook; the endless state and `endlessTileAt` were already exposed.
