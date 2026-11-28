# Codebase map (SPARK RUN browser game)

Working dir: SPEC.md (~74 KB, SDD v1.2; read in offset/limit chunks), index.html, css/style.css, js/{sim,main,render,view3d,audio}.js.
No test files or node_modules in the workspace; the verifier runs its own suite.

- js/sim.js: pure simulation (no DOM, no wall-clock). Grows with every milestone; read it whole before editing.
  - IIFE with 'use strict'. Holds MAZE rows (walkable chars '.', 'o', ' ', 'P'), TEMPLATES, PHASES, ENDLESS_OVERLOAD = 360,
    mulberry32, speedTable(level).
  - createSim(hooks) builds state `s`. Hooks are the only sim-to-UI channel: onSfx, onPhase, onAnnounce.
  - Helpers: tileAt, mazeWalkable, neighbourWalkable, wrapCol, onCentre, chooseDir (7.5 rule), startOverload/endOverload,
    updateSpark, die(cause), checkCollisions.
  - Classic drones: 4-entry s.drones loop. Endless drones: list on s.endless, handled in branches gated by gameMode 'endless'.
  - Section "// ---- endless mode (section 14) ----": startEndless(opts), endlessTileAt(x, y), chunk generation
    (drone markers H, L, Z, F, W), drone AI and movement (M15), glitch (M14), chain and overflow (M17),
    power-ups (M18: P-tile pickups, collection, power timer, laser/freeze/bomb/stealth/fire/magnet effects).
  - Endless tick order follows 14.4: movement and collection, drones, contacts, power effects and timers, glitch, generation.
  - reset({mode, seed, phase, loadout}): classic reset sets gameMode 'classic', endless null, clears endless drones.
  - getState(): reports `drones` for both modes and `endless.pickups` (uncollected, live rows, generation order).
    Anything read by tests (hunter target, speed, pickups) must be refreshed here too.
  - `debug` object: test hooks (setDrone, clearDrones, spawnDrone, setGlitch, ...). Confirm a name exists before a test uses it.
- js/main.js: init(); lsGet/lsSet (try/catch); onPhase(phase, prev, s) (game-over branch saves high score and bestDistance);
  announce(text) (clears, then shows text in #announcer); builds the `SparkRun` test object with keys
  reset, step, input, key, getState, endless, debug, view3d, testMode. It wraps every key of sim.debug automatically,
  so a new debug fn needs no main.js edit. Exposes SparkRun.endless.tileAt -> sim.endlessTileAt.
  Persistent keys: sparkrun.highScore, sparkrun.bestDistance.
  HUD: #hud-chain and #hud-distance (index.html) show only in endless games; #hud-chain follows s.endless.chain.
  The 3D view is created after the sim. Passes the endless tile lookup into both renderers.
- js/render.js: createRenderer(canvas, maze, W, H); 2D drawing with a classic path and an endless path (M16).
  Already draws 'P' tiles (M18 needed no change). Endless view scrolls with viewTop = player.y - 20 and paints the glitch
  over every pixel south of glitchY.
- js/view3d.js: 3D projection (use SPEC formulas exactly) and scene. Reads state only, never writes it.
  Endless camera, live-row walls, drone colours, glitch quad (M16) and pickup sprites (M18, colours from SPEC 14.8)
  are in the endless branch.
- js/audio.js: small audio module.
- index.html: loads the scripts; opened from file:// with ?test=1 for tests. Holds #announcer and #hud-chain.
- Which files each milestone touched: presentation (M16) touched render.js, view3d.js, main.js, index.html; rule-only (M17)
  touched sim.js and main.js plus the onAnnounce hook; power-ups (M18) touched sim.js and view3d.js.

Test setup: headless Chromium via Playwright, `require('playwright')` from the working dir (worked in M15–M18).
A quick Node check can load sim.js with vm.runInNewContext(src, {window: win}) and use win.SparkSim.create({}).
