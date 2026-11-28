# Codebase map (SPARK RUN browser game)

Working dir: SPEC.md (~74 KB, SDD v1.2; read in offset/limit chunks), index.html, css/style.css, js/{sim,main,render,view3d,audio}.js.
No test files or node_modules in the workspace; the verifier runs its own suite.

- js/sim.js: pure simulation (no DOM, no wall-clock). Grows with every milestone; read it whole before editing.
  - IIFE with 'use strict'. Holds MAZE rows, TEMPLATES, PHASES, ENDLESS_OVERLOAD = 360, mulberry32, speedTable(level).
  - createSim(hooks) builds state `s`. Helpers: tileAt, mazeWalkable (chars '.', 'o', ' ', 'P'), neighbourWalkable,
    wrapCol, onCentre, chooseDir (7.5 rule), startOverload/endOverload, updateSpark, die(cause), checkCollisions.
  - Classic drones: 4-entry s.drones loop. Endless drones: list on s.endless, handled in branches gated by gameMode 'endless'.
  - Section "// ---- endless mode (section 14) ----": startEndless(opts), endlessTileAt(x, y), chunk spawn of drones
    (marker H, L, Z, F, W), per-type drone AI and movement (M15), glitch logic (M14: movement, speed schedule,
    glitch-contact death, freeze, setGlitch, row discard, droneLost event).
  - reset({mode, seed, phase, loadout}): classic reset sets gameMode 'classic', endless null, clears endless drones.
  - getState(): reports `drones` for both modes. Anything read by tests (hunter target, speed) must be refreshed here too.
  - `debug` object: test hooks (setDrone, clearDrones, spawnDrone, setGlitch, ...).
- js/main.js: init(); lsGet/lsSet (try/catch); onPhase(phase, prev, s) (gameOver branch saves high score and bestDistance);
  builds the `SparkRun` test object. It wraps every key of sim.debug automatically, so a new debug fn needs no main.js edit.
  Exposes SparkRun.endless.tileAt -> sim.endlessTileAt. Persistent keys: sparkrun.highScore, sparkrun.bestDistance.
- js/render.js: createRenderer(canvas, maze, W, H); 2D tile drawing.
- js/view3d.js: 3D projection (use SPEC formulas exactly).
- js/audio.js: small audio module.
- index.html loads the scripts; the game is opened from file:// with ?test=1 for tests.

Test setup: headless Chromium via Playwright, `require('playwright')` from the working dir (resolved in the M15 run).
A quick Node check can load sim.js with vm.runInNewContext(src, {window: win}) and use win.SparkSim.create({}).
