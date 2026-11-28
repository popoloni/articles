# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `audio.js`, `render.js`, `view3d.js`, `main.js`. Endless HUD items: `#hud-chain`, `#hud-distance`. `[hidden]` hides them (CSS uses !important).
- `js/sim.js`: one IIFE closure, no DOM, no wall-clock time. Find code by name, not line number:
  - `MAZE`, `CHUNK_TEMPLATES` (after `var W = 27, H = 29;`); `PHASES`; `s.flags = {invulnerable, freezeDrones, freezeGlitch}`.
  - `isEndless()`, `endlessChar` (behind `endlessTileAt`), `ensureChunks()`, `die(cause)`, `emit`, `sfx`.
  - `emit(type, details)` pushes to `s.events` (capped at 50). It also calls the optional `hooks.onEvent(type, ev)` passed to `create` (M17), so the DOM side can react without sim touching the DOM.
  - Endless collecting (`endlessEat`, near the overload code): bit value formula, chain counter, `bestChain`, overflow at chain 256, `chainBroken` on entering a space. Power-ups and big/magnet bits are not built yet (later milestones).
  - `tickOnce` dispatches by phase. `ready` lasts 120 ticks.
  - `var debug = {...}` (~line 1263 and later): all test hooks. Endless-only hooks guard on `s.endless`.
  - Return tail exposes `debug`, `endlessTileAt`, `getState`, etc.
- Endless state (`s.endless`, from `reset({ mode: 'endless' })`): topRow -47, glitchY 6, glitchSpeed 2, playTicks 0, liveLimit 8, bottomRow 0, viewTop -22, 3 chunks, `chain`, `bestChain`.
- Drones (M15): markers `H L Z F W` spawn in row-major order, ids from 1 per game. Hooks: `spawnDrone(type, x, y, dir?)` returns the id, `clearDrones`, `setDrone(id, …)`.
- `js/main.js`: builds `window.SparkRun` (~line 290). Wraps every `sim.debug` key as `SparkRun.debug.*`, so a new hook needs no main.js edit. Exposes `SparkRun.endless = {tileAt}` and passes `sim.endlessTileAt` to both renderers. Toggles endless HUD. Owns loop, input, overlay, announcer (`announce(text)`).
  - Sim is created with `onEvent`; the `overflow` event calls `announce('Overflow')` (M17).
- `render.js` (2D) and `view3d.js` (3D): classic reads `s.tiles`. Endless reads walls and pickups through `tileAt`. The glitch overlay is drawn last (M16).
- `reset()` gives classic with `endless: null`. `reset({ mode: 'endless' })` gives lives 1, level 1, bitsRemaining -1.
- Coordinates are mode-aware: endless has no column wrap and no tunnel.
- Keep main.js edits to hook exposure, HUD and announcer wiring. Game logic goes in sim.js.
