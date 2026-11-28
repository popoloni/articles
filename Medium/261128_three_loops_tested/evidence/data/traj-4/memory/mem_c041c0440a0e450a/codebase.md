# SPARK RUN codebase (browser game, plain JS, no build step)

Layout (lane root holds SPEC.md, index.html, css/style.css, js/*.js):
- `js/sim.js`: simulation, one IIFE closure, no DOM and no wall-clock time. Holds MAZE, state `s`,
  `reset(opts)`, tick logic, `tileAt`, drone and chain logic, collisions (`die()`). `sim.debug` is the test-hook object.
  Endless logic lives in `endlessTick`; the glitch step runs there after the overload countdown (M14).
- `js/endless.js`: endless-mode data. Six 27x16 chunk templates (S, A-F) with wall borders, `mulberry32`,
  template parsing (drone markers become bits). Exposed as `window.SparkEndless`. Loaded from index.html
  before the other scripts.
- `js/main.js`: page shell and loop. Builds `window.SparkRun` (reset, step, getState, debug). Its `debug`
  object wraps every `sim.debug` key (copied around lines 278-280), so new keys in `sim.debug` are exposed
  automatically. The endless snapshot is returned as `endless: sim.endless` (~line 298).
- `js/render.js` (2D) and `js/view3d.js` read the maze tiles. Classic code assumes the 29-row grid.
- `js/audio.js`, `css/style.css`: not touched by M13 or M14.

Hook wiring:
- Adding a test hook means adding it to `sim.debug` in sim.js. main.js picks it up, so no main.js edit is needed.
- `setFlags` in `sim.debug` takes a flag object; new flags such as `freezeGlitch` go there.
- Classic mode must stay unchanged. Guard endless-only behaviour with `gameMode === 'endless'`.
- Classic `reset()` gives `gameMode: 'classic'` and `endless: null`. Endless reset is `reset({ mode: 'endless' })`.

Endless state (M14 additions in `s.endless`):
- `glitchY`, `glitchSpeed`, `freezeGlitch` flag, `distance` and `bestDistance` (updated on every playing tick
  and in `setPlayer`, via one shared distance helper).
- `droneLost` check exists but is inert until endless drones arrive (M15).
