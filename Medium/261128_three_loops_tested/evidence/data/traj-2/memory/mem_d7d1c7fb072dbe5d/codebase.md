# Codebase: SPARK RUN (plain browser JS, no build step)

Line numbers drift; grep first.
- `js/sim.js`: no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(hooks)`.
  - `createSim` ~272: `score`, `highScore`, `bestDistance`, `lives`, `gameMode`. Reset path ~1325 (`updateHigh()`, `s.flags`, `s.events`).
  - Constants ~185-200: `PICKUP_TYPES`, `DEFAULT_LOADOUT`, `validLoadout`, `DRONE_MARKERS 'HLZFW'`, `DRONE_TYPES`.
  - Endless engine (`mulberry32`, `endlessTileAt`) ~58. `emit(type, details)` ~297 calls `hooks.onEvent`.
  - `die(cause)` ~697. `newEndlessState(loadout)` ~729. `endlessGenerate()` ~755 assigns pickups. `discardRows()` ~850.
  - Chain rules: `endlessEat` (also collects pickups), `breakChain`, `overflow`.
  - `glitchStep()` ~790-810. `hooks.onTick` ~1140. Endless reset ~1165. `key(code)` ~1386 (title keys, `KeyE`). `var debug = {...}` ~1276.
- `js/main.js`: `announce` ~30 writes `#announcer`. `onPhase` ~36 drives title and game-over text. `SparkSim.create` ~56; `onEvent` announces `overflow` and `powerup`. Wraps every `sim.debug` member. Best-distance persistence (`lsGet`/`lsSet` ~10) lives here.
- `js/render.js` (2D): `curTop` ~277; `endlessWalls` ~121; drone colour by `d.name` ~169.
- `js/view3d.js`: tile loop must tolerate empty arrays; draws `s.endless.pickups` ~191-200.
- `index.html`: `#hud-chain`, `#hud-distance`, `#announcer`.

Wiring rules:
- New test hook: add to `debug` in `sim.js`; `main.js` wraps it. Adding only in `main.js` does not work.
- Hooks live on `SparkRun.debug.*`, not top-level `SparkRun` (`setFlags` there threw in M17).
- Sim-to-UI signals go through `emit` -> `onEvent`. Overlay text and storage live in `main.js`; rules live in `sim.js`.
- Grep `render.js` and `view3d.js` before adding render code; views may already read the field.
- Endless has `s.tiles` empty. Classic-only paths must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide; power step; `glitchStep()`; `playTicks` increments; generation.
- `freezeGlitch` lives in `s.flags`; glitch state lives on the endless object. `die(cause)` sets the `death` cause.
- Most milestone logic already exists (M15 to M20). Read `endless*` code first and reuse `endlessTileAt` and the classic chooser.
