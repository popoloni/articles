# Codebase: SPARK RUN (plain browser JS, no build step)

Line numbers shift; grep first.
- `js/sim.js`: no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(hooks)`.
  - `createSim` initial state ~272: `score`, `highScore`, `bestDistance` (M19), `lives`, `gameMode`.
  - Constants ~185-200: `PICKUP_TYPES`, `DEFAULT_LOADOUT`, `validLoadout`, `DRONE_MARKERS 'HLZFW'`, `DRONE_TYPES`.
  - Endless engine (`mulberry32`, `endlessTileAt`) ~58. `emit(type, details)` ~297 calls `hooks.onEvent`.
  - `die(cause)` ~697 sets lives, emits `death`, enters `dying`.
  - `newEndlessState(loadout)` ~729: `chunks`, `glitchY`, `playTicks`, `chain`, `overflows`, `drones`, `pickups`.
  - `endlessGenerate()` ~755 assigns pickups. `discardRows()` ~850 drops rows south of `glitchY + 2` and their pickups.
  - Chain rules: `endlessEat`, `breakChain`, `overflow`. Pickup collection is in `endlessEat`.
  - `glitchStep()` ~790-810. `hooks.onTick` ~1140. Endless reset ~1165. Key handling `key(code)` ~1386 (title keys, `KeyE`). `var debug = {...}` ~1276.
- `js/main.js`: `announce(text)` ~30 writes `#announcer`. `onPhase(phase, prev, s)` ~36 drives title and game-over overlay text. `SparkSim.create` ~56; `onEvent` announces `overflow` and `powerup`. Wraps every `sim.debug` member. Best-distance persistence (localStorage) is here.
- `js/render.js`: 2D canvas. `curTop` ~277. Drone colour by `d.name` ~169.
- `js/view3d.js`: tile loop must tolerate empty arrays. Draws `s.endless.pickups` ~191-200.
- `index.html`: `#hud-chain`, `#hud-distance`, `#announcer`.

Wiring rules:
- New test hook: add to `debug` in `sim.js`; `main.js` wraps it. Adding only in `main.js` does not work.
- Hooks live on `SparkRun.debug.*`, not top-level `SparkRun` (`setFlags` there threw in M17).
- Sim-to-UI signals go through `emit` -> `onEvent`.
- Overlay/title text and browser storage live in `main.js`; game rules live in `sim.js`.
- Views may already read the field you need; grep `render.js` and `view3d.js` before adding render code (M18).
- Endless has `s.tiles` empty. Classic-only paths must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide; power step; `glitchStep()`; `playTicks` increments; generation.
- Glitch state lives on the endless object; `freezeGlitch` lives in `s.flags`. `die(cause)` sets the `death` cause.
- Most milestone logic may already exist (M15 to M19). Read `endless*` code first and reuse `endlessTileAt` and the classic chooser.
