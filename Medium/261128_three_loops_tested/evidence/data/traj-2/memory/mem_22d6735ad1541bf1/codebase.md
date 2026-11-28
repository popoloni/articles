# Codebase: SPARK RUN (plain browser JS, no build step)

Line numbers shift; grep first.
- `js/sim.js`: no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(hooks)`.
  - Constants ~185-200: `PICKUP_TYPES`, `DEFAULT_LOADOUT`, `validLoadout`, `DRONE_MARKERS 'HLZFW'`, `DRONE_TYPES`.
  - Endless engine (`mulberry32`, `endlessTileAt`) ~58. `emit(type, details)` ~297 calls `hooks.onEvent`.
  - `newEndlessState(loadout)` ~729: `chunks`, `glitchY`, `playTicks`, `chain`, `overflows`, `drones`, `pickups`.
  - `endlessGenerate()` ~755 assigns pickups (M18). `discardRows()` ~850 drops rows south of `glitchY + 2` and their pickups.
  - Chain rules: `endlessEat`, `breakChain`, `overflow` (M17). Pickup collection is in `endlessEat` (M18).
  - `glitchStep()` ~790-810. `hooks.onTick` ~1140. Endless reset ~1165. `var debug = {...}` ~1276.
- `js/main.js`: `announce(text)` ~30 writes `#announcer`. `SparkSim.create` ~56; `onEvent` announces `overflow` ("Overflow") and `powerup` (M18). Wraps every `sim.debug` member.
- `js/render.js`: 2D canvas. `curTop` ~277. Drone colour by `d.name` ~169.
- `js/view3d.js`: tile loop must tolerate empty arrays. Draws `s.endless.pickups` ~191-200.
- `index.html`: `#hud-chain`, `#hud-distance`, `#announcer`.

Wiring rules:
- New test hook: add to `debug` in `sim.js`; `main.js` wraps it. Adding only in `main.js` does not work.
- Hooks live on `SparkRun.debug.*`, not top-level `SparkRun` (`setFlags` there threw in M17).
- Sim-to-UI signals go through `emit` -> `onEvent`.
- Views may already read the field you need; grep `render.js` and `view3d.js` before adding render code (M18).
- Endless has `s.tiles` empty. Classic-only paths must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide; power step (M18); `glitchStep()`; `playTicks` increments; generation.
- Glitch state lives on the endless object; `freezeGlitch` lives in `s.flags`. `die(cause)` sets the `death` cause.
- Most milestone logic may already exist. Read `endless*` code and reuse `endlessTileAt` and the classic chooser (M15).
