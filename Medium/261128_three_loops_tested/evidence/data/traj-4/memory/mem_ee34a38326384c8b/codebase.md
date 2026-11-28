# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `js/audio.js`, `js/render.js`, `js/view3d.js`, `js/main.js`.
- `js/sim.js` (~800+ lines): one `(function () { 'use strict'; ... })()` closure with no DOM and no wall-clock time. Holds MAZE (27x29 classic), the `CHUNK_TEMPLATES` A–F and S block (added after `var W = 27, H = 29;`), `reset(opts)`, `getState()`, `step(n)`, endless generation, scoring, overload, and the `debug` object.
- `js/main.js`: page shell. Builds `window.SparkRun` (around line 280) from `sim.create()`. It wraps every key of `sim.debug` as `SparkRun.debug.*`, and exposes `SparkRun.endless = { tileAt: sim.endlessTileAt }`. Also owns the real-time loop, input (KeyE on title starts endless), HUD and overlay. Hooks: `onPhase`, `onTick`.
- `js/render.js` and `js/view3d.js` read the classic maze. Endless tiles reach them only through the sim's accessors.
- `reset({ mode: 'endless' })` sets gameMode 'endless', lives 1, level 1, bitsRemaining -1, and the endless object. A plain `reset()` returns classic with `endless: null`.
- Coordinate helpers in sim.js are mode-aware: endless has no column wrap and no tunnel; classic keeps both.
- Keep `main.js` edits to one-line hook exposure. Put game logic in `sim.js`.
