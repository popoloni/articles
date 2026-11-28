# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `audio.js`, `render.js`, `view3d.js`, `main.js`. Endless HUD items: `#hud-chain`, `#hud-distance`. `[hidden]` hides them (CSS uses !important).
- `js/sim.js`: one IIFE closure, no DOM, no wall-clock time. Find code by name, not line number:
  - `MAZE`, `CHUNK_TEMPLATES` (after `var W = 27, H = 29;`); `PHASES`; `s.flags = {invulnerable, freezeDrones, freezeGlitch}`.
  - `isEndless()`, `endlessChar` (behind `endlessTileAt`), `ensureChunks()`, `die(cause)`, `emit`, `sfx`.
  - Endless drone code (M15) sits just before the endless tick. `endlessPlayingTick()` holds the §14.4 order: glitch move, glitch kill, drone steps.
  - `tickOnce` dispatches by phase. `ready` lasts 120 ticks.
  - `var debug = {...}` (~line 1263): all test hooks. Endless-only hooks guard on `s.endless`.
  - Return tail exposes `debug`, `endlessTileAt`, `getState`, etc.
- Endless state (`s.endless`, from `reset({ mode: 'endless' })`): topRow -47, glitchY 6, glitchSpeed 2, playTicks 0, liveLimit 8, bottomRow 0, viewTop -22, 3 chunks, `chain`.
- Drones (M15): markers `H L Z F W` spawn in row-major order, ids from 1 per game. Hooks: `spawnDrone(type, x, y, dir?)` returns the id, `clearDrones`, `setDrone(id, …)`.
- `js/main.js`: builds `window.SparkRun` (~line 280). Wraps every `sim.debug` key as `SparkRun.debug.*`, so a new hook needs no main.js edit. Exposes `SparkRun.endless = {tileAt}` and passes `sim.endlessTileAt` to both renderers. Toggles endless HUD. Owns loop, input, overlay.
- `render.js` (2D) and `view3d.js` (3D): classic reads `s.tiles`. Endless reads walls and pickups through `tileAt`. The glitch overlay is drawn last (M16).
- `reset()` gives classic with `endless: null`. `reset({ mode: 'endless' })` gives lives 1, level 1, bitsRemaining -1.
- Coordinates are mode-aware: endless has no column wrap and no tunnel.
- Keep main.js edits to hook exposure and HUD wiring. Game logic goes in sim.js.
