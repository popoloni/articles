# SPARK RUN codebase (browser game, plain JS, no build step)

Spec: SPEC.md (SDD v1.2). Section 11 = acceptance criteria. Section 14 = endless mode OVERFLOW (M13–M20).

## Files and roles
- index.html: loads scripts with `defer`, in this order: sim.js, endless.js, audio.js, render.js, view3d.js, main.js. A new script must be added here before main.js.
- js/sim.js (~800 lines): pure simulation, no DOM, no wall-clock time. Exposes `window.SparkSim.create(...)`. Holds MAZE, mulberry32 RNG, speedTable, modeSchedule, reset / tickOnce / getState, and a `debug` object of test hooks.
- js/endless.js: `window.SparkEndless`. Chunk TEMPLATES (S, A–F; each 16 rows × 27 chars, '#' on both edges), `createWorld(seed)` with `generateNext()`, a row store behind `tileAt`, loadout validation.
- js/main.js: real-time loop (TICK_MS = 1000/60), input, HUD, overlay, test hook. Wraps every `sim.debug[k]` so it redraws and updates HUD. Publishes `window.SparkRun = { reset, getState, debug, endless: { tileAt } }`. TEST_MODE is enabled by `?test=1` in the URL.
- js/render.js (2D, reads maze[r][c]), js/view3d.js (3D projection), js/audio.js, css/style.css.

## Sim conventions
- Classic `reset()` must keep `endless: null`. Endless is selected with `reset({ mode: 'endless' })`.
- Endless start: lives 1, level 1, bitsRemaining -1, chase mode with timer -1, no drones, Spark at (13, -2) facing up, topRow -47.
- Chunks generate after every tick and reset, and emit `chunk` events.
- Chunk RNG is `mulberry32(seed + 1000)`. Reference sequences (verified): seed 1 → S,A,B; seed 2 → S,C,D,C,C,C; seed 3 → S,C,B,F,F,D; seed 7 → S,F,B,A,C,A. The 14.10 example ['S','C','A'] is illustrative only.
- Classic phase timing: phase 'ready' at tick 119, 'playing' at tick 120. Classic movement is 7.5 tiles/s.
