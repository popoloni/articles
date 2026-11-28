# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `js/audio.js`, `js/render.js`, `js/view3d.js`, `js/main.js`.
- `js/sim.js`: one `(function () { 'use strict'; ... })()` closure. No DOM, no wall-clock time. Find code by function name, since line numbers drift between attempts:
  - `MAZE` (27x29 classic) and `CHUNK_TEMPLATES` A–F plus S, placed after `var W = 27, H = 29;`.
  - `PHASES` array: title, ready, playing, paused, dying, levelComplete, gameOver.
  - State `s.flags = { invulnerable, freezeDrones, freezeGlitch }`.
  - `isEndless()`, `tileXOf`/`tileYOf`, `endlessChar(x, y)` (endless tile lookup behind `endlessTileAt`), `ensureChunks()`, `emit(type, details)`, `sfx(name)`.
  - `die(cause)`: lives -= 1, emits `death`, sets phase `dying`.
  - `endlessPlayingTick()`: endless tick in §14.4 order. Glitch movement and the glitch contact kill live here.
  - `tickOnce`: dispatches by phase. The `ready` phase counts 120 ticks, then moves to `playing`.
  - `input(dir)`, `key(code)`: player input.
  - Tail: `return { s, reset, step, input, key, getState, debug, endlessTileAt, togglePause, toggleMute, MAZE, W, H }`, then `window.SparkSim = ...`.
- Endless state (`s.endless`, set by `reset({ mode: 'endless' })`): topRow -47, glitchY 6, glitchSpeed 2, playTicks 0, liveLimit 8, bottomRow 0, viewTop -22, 3 chunks.
- Discard rule in `endlessChar`: `y > Math.min(e.liveLimit, e.glitchY + 2)` returns null. Also returns null for `y > 0`, `y < topRow`, and ungenerated rows.
- `js/main.js`: page shell. Builds `window.SparkRun` (around line 280) from `sim.create()`. It wraps every key of `sim.debug` as `SparkRun.debug.*` automatically, so a new debug function needs no main.js edit (confirmed for `setGlitch` in M14). It also exposes `SparkRun.endless = { tileAt: sim.endlessTileAt }`. Owns the real-time loop, input (KeyE on title starts endless), HUD, overlay. Hooks: `onPhase`, `onTick`.
- `js/render.js`, `js/view3d.js`: read the classic maze only. Endless tiles reach them only through sim accessors.
- `reset()` returns classic with `endless: null`. `reset({ mode: 'endless' })` sets gameMode 'endless', lives 1, level 1, bitsRemaining -1.
- Coordinate helpers are mode-aware: endless has no column wrap and no tunnel; classic keeps both.
- Keep `main.js` edits to one-line hook exposure. Put game logic in `sim.js`.
