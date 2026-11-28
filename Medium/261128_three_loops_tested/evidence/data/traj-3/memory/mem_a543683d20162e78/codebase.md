# Codebase map (SPARK RUN)

Workspace: SPEC.md (~74 KB, read in chunks), index.html, css/style.css, js/{sim,main,render,view3d,audio}.js.
- js/sim.js: pure simulation (no DOM, no wall clock). Read it whole before editing.
  - IIFE, 'use strict'. MAZE, TEMPLATES, PHASES, ENDLESS_OVERLOAD = 360, mulberry32, speedTable.
  - createSim(hooks): sim-to-UI channel is only onSfx, onPhase, onAnnounce.
  - state.flags {invulnerable, freezeDrones, freezeGlitch} exist for harness use.
  - key(): title phase: Enter starts classic, KeyE starts endless (seed 1, default loadout, phase 'ready').
  - Endless section "// ---- endless mode (section 14) ----": startEndless, endlessTileAt, chunk generation,
    drones (M15), glitch (M14), chain/overflow (M17), power-ups (M18: collectPickup, grantPower).
  - die(cause) sits under "// ---- collisions ----".
  - Tick order (14.4): movement and collection, drones, contacts, power effects, glitch, generation.
  - reset({mode, seed, phase, loadout}): classic reset sets gameMode 'classic', endless null, clears endless drones.
  - getState() refreshes derived values, endless speeds and targets first. Anything tests read must be refreshed there.
  - `debug`: test hooks (setDrone, clearDrones, spawnDrone, setGlitch, givePower, ...). Confirm a name exists first.
- js/main.js: init(); lsGet/lsSet (try/catch); onPhase saves highScore and bestDistance at game over; announce(text)
  writes #announcer. Builds `SparkRun` {reset, step, input, key, getState, endless, debug, view3d, testMode}; every
  sim.debug key is wrapped (wrapper also redraws 3D and HUD). Keys: sparkrun.highScore, sparkrun.bestDistance.
- js/render.js: createRenderer(canvas, maze, W, H); 2D classic and endless paths; draws 'P' tiles.
- js/view3d.js: 3D projection and scene; reads state only (endless camera, walls, drones, glitch quad, pickups).
- index.html: run from file:// with ?test=1. Holds #announcer, #hud-chain, #hud-distance.
- Files touched: M16 render, view3d, main, index.html; M17 sim, main; M18 sim, view3d; M19 sim, main; M20 none.

Test setup: headless Chromium via Playwright. `require('playwright')` worked M15–M18; in M19 it resolved from a
global install, so check with require.resolve first.
