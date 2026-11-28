# Codebase map (SPARK RUN browser game)

Working dir holds SPEC.md (~74 KB; read it in offset/limit chunks or with allow_large), index.html, css/style.css, js/*.js.

- js/sim.js (~970 lines after M13, larger after M14): pure simulation, no DOM, no wall-clock.
  - Wrapped in an IIFE with 'use strict'. Holds MAZE (string rows), ENDLESS_OVERLOAD = 360, mulberry32 PRNG.
  - reset({mode, seed, phase, loadout}) sets state. Classic reset: gameMode 'classic', endless null, endless drones cleared.
  - endlessTileAt(x, y) is the tile lookup for endless chunks.
  - Glitch logic (M14) lives in sim.js: glitch movement, speed schedule, glitch-contact death, freeze, setGlitch.
    Rows south of the glitch front are deleted from the world grid; drones the glitch reaches emit a `droneLost` event.
  - getState() reports state for tests and the renderer; `drones` lists entries.
  - `debug` object holds test hooks (setDrone, clearDrones, spawnDrone, ...).
- js/main.js: init(); localStorage helpers lsGet/lsSet (wrapped in try/catch).
  - onPhase(phase, prev, s) switches on phase; the 'gameOver' branch saves high score (and bestDistance, M14).
  - Persistent keys: `sparkrun.highScore`, `sparkrun.bestDistance`. Load at startup, save on gameOver.
  - Builds the `SparkRun` test hook object. Wraps every key of sim.debug, so a new sim.debug function is exposed automatically.
  - Exposes SparkRun.endless.tileAt -> sim.endlessTileAt.
  - Input: swipe/pointer handlers on el.canvas and el.view3d; d-pad buttons.
- js/render.js: createRenderer(canvas, maze, W, H); 2D tile drawing.
- js/view3d.js: 3D projection. Use the SPEC projection formulas exactly (depth < 0.05 means no projection; f = (H/2)/tan(fov/2)).
- js/audio.js: small audio module.
- index.html loads the scripts; the page is opened from file:// with ?test=1 for tests.

Test setup: headless Chromium via Playwright (`require('playwright')`) against file:// index.html. No test files exist in the workspace; the verifier runs its own suite.
