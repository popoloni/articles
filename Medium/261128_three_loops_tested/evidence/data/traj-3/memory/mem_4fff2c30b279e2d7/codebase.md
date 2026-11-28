# Codebase map (SPARK RUN browser game)

Working dir: SPEC.md (~74 KB, SDD v1.2; read in offset/limit chunks), index.html, css/style.css, js/{sim,main,render,view3d,audio}.js.
No test files or node_modules in the workspace; the verifier runs its own suite.

- js/sim.js: pure simulation (no DOM, no wall-clock). Grows with every milestone; read it whole before editing.
  - IIFE with 'use strict'. Holds MAZE rows, TEMPLATES, PHASES, ENDLESS_OVERLOAD = 360, mulberry32, speedTable(level).
  - createSim(hooks) builds state `s`. Helpers: tileAt, mazeWalkable (chars '.', 'o', ' ', 'P'), neighbourWalkable,
    wrapCol, onCentre, chooseDir (7.5 rule), startOverload/endOverload, updateSpark, die(cause), checkCollisions.
  - Hooks passed into createSim are the only sim-to-UI channel: onSfx, onPhase, onAnnounce (added M17).
  - Classic drones: 4-entry s.drones loop. Endless drones: list on s.endless, handled in branches gated by gameMode 'endless'.
  - Section "// ---- endless mode (section 14) ----": startEndless(opts), endlessTileAt(x, y), chunk spawn of drones
    (marker H, L, Z, F, W), per-type drone AI and movement (M15), glitch logic (M14), chain and overflow logic (M17).
  - Chain/overflow (M17): bit value by chain band, chain/bestChain counters, chain break when Spark enters an empty tile
    (emits chainBroken), overflow branch (destroys endless drones, +100 each, overflows++, chain = 0, emits overflow).
  - reset({mode, seed, phase, loadout}): classic reset sets gameMode 'classic', endless null, clears endless drones.
  - getState(): reports `drones` for both modes. Anything read by tests (hunter target, speed) must be refreshed here too.
  - `debug` object: test hooks (setDrone, clearDrones, spawnDrone, setGlitch, ...).
- js/main.js: init(); lsGet/lsSet (try/catch); onPhase(phase, prev, s) (gameOver branch saves high score and bestDistance);
  announce(text) (clears, then shows text in #announcer); builds the `SparkRun` test object. It wraps every key of
  sim.debug automatically, so a new debug fn needs no main.js edit. Exposes SparkRun.endless.tileAt -> sim.endlessTileAt.
  Persistent keys: sparkrun.highScore, sparkrun.bestDistance.
  Also owns the HUD: #hud-chain and #hud-distance (in index.html) are shown only in endless games and hidden in classic;
  #hud-chain follows s.endless.chain. Passes the endless tile lookup into both renderers.
- js/render.js: createRenderer(canvas, maze, W, H); 2D drawing. Has a classic path and an endless path (added M16).
  Endless 2D view scrolls with viewTop = player.y - 20 and paints the glitch over every pixel south of glitchY.
- js/view3d.js: 3D projection (use SPEC formulas exactly) and scene. Reads state only, never writes it.
  Endless camera, live-row walls, drone colours and the glitch quad are in the endless branch (added M16).
- js/audio.js: small audio module.
- index.html loads the scripts; the game is opened from file:// with ?test=1 for tests. Holds #announcer, #hud-chain.
- Presentation milestones (M16) touched only render.js, view3d.js, main.js, index.html; sim rules were already complete.
- Rule-only milestones (M17) touched sim.js and main.js, plus the new onAnnounce hook.

Test setup: headless Chromium via Playwright, `require('playwright')` from the working dir (resolved in M15, M16, M17).
A quick Node check can load sim.js with vm.runInNewContext(src, {window: win}) and use win.SparkSim.create({}).
