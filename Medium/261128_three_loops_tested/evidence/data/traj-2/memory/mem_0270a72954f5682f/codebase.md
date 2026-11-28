# Codebase: SPARK RUN (plain browser JS, no build step)

Files (relative to working dir; line numbers shift, grep first):
- `js/sim.js`: simulation. No DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(hooks)`.
  - Endless engine (templates, `mulberry32`, `endlessTileAt`) ~line 58. `createSim` ~265. Classic `reset()` ~288.
  - `emit(type, details)` ~297; calls `hooks.onEvent` (added M17). `addScore` ~316. `endlessTile(c, y)` ~328.
  - `newEndlessState(loadout)` ~729: `chunks`, `glitchY`, `glitchSpeed`, `playTicks`, `distance`, `chain`, `bestChain`, `overflows`, `drones`.
  - Chain rules in endless: `endlessEat`, `breakChain`, `overflow` (M17). Endless reset `s.endless = newEndlessState(...)` ~1165.
  - `glitchStep()` ~790-810. `hooks.onTick` ~1140. `var debug = {...}` ~1276.
- `js/main.js`: loop, input, HUD, overlay, 3D controls, `?test=1` hook.
  - `announce(text)` ~30 writes `#announcer`. HUD refs (`hudChain`, `hudChainItem`) ~18. `setText`/`updateHud` ~118-121 (cached per key, runs every frame).
  - `SparkSim.create` ~54 (passes `onEvent` since M17). Builds `SparkRun` from `reset`, `step`, `input`, `key`, `getState`, `debug` (wraps every `sim.debug` member), `endless.tileAt` (~296-330).
- `js/render.js`: 2D canvas. Endless `curTop` ~277 = `player.y - 20`. `cy(y)` ~131. Drone colour by `d.name` ~169.
- `js/view3d.js`: 3D view. Tile loop must tolerate empty tile arrays. Endless has its own wall/tile scan and glitch quad.
- `index.html`: `#hud-chain`, `#hud-distance` (hidden until endless), `#announcer`.
- `css/style.css`, `js/audio.js`: rarely touched.

Wiring rules:
- New test hook: add it to `debug` in `sim.js`; `main.js` wraps it. Adding it only in `main.js` does not work.
- Hooks live on `SparkRun.debug.*` (and `sim.debug`), not on top-level `SparkRun`. `setFlags` on the top level threw in M17.
- Sim-to-UI signals: events from `emit` reach `main.js` through `onEvent`; phase changes drive the announcer.
- Endless has no classic tiles (`s.tiles` empty). Classic-only paths in sim, render or 3D must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide (M15); `glitchStep()`; `playTicks` increments; then generation.
- Glitch state is on the endless object (`glitchY`, `glitchSpeed`, `playTicks`). `freezeGlitch` lives in `s.flags`.
- `die(cause)` puts the cause string on the `death` event.
- Most of a milestone's logic may already exist (M16 and M17 needed only small edits). Read `endless*` code before writing new logic, and reuse `endlessTileAt` and the classic chooser (M15).
