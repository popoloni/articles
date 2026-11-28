# Codebase map (SPARK RUN)

Workspace: SPEC.md (~74 KB, read in chunks), index.html, css/style.css, js/{sim,main,render,view3d,audio}.js.
No test files; the verifier runs its own suite.

- js/sim.js: pure simulation (no DOM, no wall clock). Read it whole before editing.
  - IIFE, 'use strict'. MAZE, TEMPLATES, PHASES, ENDLESS_OVERLOAD = 360, mulberry32, speedTable.
  - createSim(hooks): the only sim-to-UI channel is hooks onSfx, onPhase, onAnnounce.
  - key(): in the title phase, Enter starts classic; KeyE starts endless (M19: seed 1, default loadout, phase 'ready').
  - Endless section "// ---- endless mode (section 14) ----": startEndless, endlessTileAt, chunk generation,
    drone AI (M15), glitch (M14), chain and overflow (M17), power-ups (M18).
  - Tick order (14.4): movement and collection, drones, contacts, power effects, glitch, generation.
  - reset({mode, seed, phase, loadout}): classic reset sets gameMode 'classic', endless null, clears endless drones.
  - getState(): refreshes derived values and endless speeds and targets first. Anything tests read must be refreshed here.
  - `debug`: test hooks (setDrone, clearDrones, spawnDrone, setGlitch, ...). Confirm a name exists before using it.
- js/main.js: init(); lsGet/lsSet (try/catch); onPhase (game over saves highScore and bestDistance); announce(text) writes
  #announcer. Builds the `SparkRun` test object {reset, step, input, key, getState, endless, debug, view3d, testMode};
  every sim.debug key is wrapped automatically. Persistent keys: sparkrun.highScore, sparkrun.bestDistance.
  - Title overlay shows OVERFLOW with an E hint; endless game over shows GAME OVER, DISTANCE n, SCORE n (M19).
  - HUD #hud-chain and #hud-distance show only in endless games.
- js/render.js: createRenderer(canvas, maze, W, H); classic and endless 2D paths; draws 'P' tiles.
- js/view3d.js: 3D projection and scene. Reads state only. Endless camera, walls, drone colours, glitch quad, pickup sprites.
- index.html: loads scripts; run from file:// with ?test=1. Holds #announcer, #hud-chain, #hud-distance.
- Files touched: M16 render, view3d, main, index.html; M17 sim, main; M18 sim, view3d; M19 sim, main (index.html unchanged).

Test setup: headless Chromium via Playwright. `require('playwright')` from the working dir worked M15–M18; in M19 it
resolved from a global install, so check with require.resolve. A quick Node check: vm.runInNewContext(src, {window: win}),
then win.SparkSim.create({}).
