# SPARK RUN codebase (browser game, plain JS, no build step)

Layout (lane root holds SPEC.md, index.html, css/style.css, js/*.js):
- `js/sim.js`: simulation, one IIFE closure, no DOM and no wall-clock time. Holds MAZE, state `s`,
  `reset(opts)`, tick/schedule logic, `tileAt`, drone and chain logic. `sim.debug` is the test-hook object.
- `js/endless.js`: endless-mode data. Six 27x16 chunk templates (S, A-F) with wall borders, `mulberry32`,
  template parsing (drone markers become bits). Exposed as `window.SparkEndless`. Loaded from index.html
  before the other scripts.
- `js/main.js`: page shell and loop. Builds `window.SparkRun` (reset, step, getState, debug). Its `debug`
  object is a wrap of `sim.debug` (copied key by key around line 278-280), so any new key added to
  `sim.debug` is exposed automatically. The endless snapshot is returned as `endless: sim.endless` (~line 298).
- `js/view3d.js` and the 2D renderer read the maze tiles. They assume the classic 29-row grid.
- `js/audio.js`, `css/style.css`: unchanged by M13.

Hook wiring:
- Adding a test hook means adding it to `sim.debug` in sim.js. main.js picks it up, so no main.js edit is needed.
- Classic mode must stay unchanged. Guard endless-only behaviour with `gameMode === 'endless'`.
- Classic `reset()` gives `gameMode: 'classic'` and `endless: null`. Endless reset is `reset({ mode: 'endless' })`.
