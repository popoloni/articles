# SPARK RUN codebase map (M13 onward)

Spec: SPEC.md (SDD v1.2, section 14 = endless mode OVERFLOW, milestones M13–M20). Treat it as read-only.

## Files
- `js/sim.js` (~800 lines): pure simulation, no DOM or wall clock. Holds MAZE, TEMPLATES, the endless world, `reset`, `tileAt`, collisions, scoring, and the `debug` object.
- `js/main.js`: page shell, real-time loop, input, HUD, 3D controls. Builds `window.SparkRun`.
  - `window.SparkRun.debug` is a pass-through of every member of `sim.debug`.
  - `window.SparkRun.endless.tileAt(x, y)` calls `sim.endlessTileAt`.
  - `window.SparkRun.view3d.setView` lives under `view3d`, not at top level.
- `js/render.js`: 2D draw; reads `s.tiles` and `s.drones` directly.
- `js/view3d.js`: 3D view; reads the sim state the same way.
- `js/audio.js`, `css/style.css`, `index.html`.

## Endless world (section 14)
- `TEMPLATES` holds `S` (start) and `A`–`F`. Each is 16 rows of 27 characters. The classic MAZE is 29 rows of 27 characters.
- Chunk 0 is `S`. Later chunks come from `mulberry32(seed + 1000)`. Generation runs only while `topRow > player.y - 40`.
- Each generated chunk emits a `chunk` event.
- Spark starts in template S. Its wall at row y = -6 limits short movement tests.
- Spark moves at 7.5 tiles/s, which is 1 tile per 8 ticks.
- `reset({mode:'endless'})` gives `gameMode 'endless'`, lives 1, level 1, `bitsRemaining -1`. A classic `reset()` gives `gameMode 'classic'` and `endless: null`. `highScore` persists across resets by design.

## Debug hooks used by the verifier
- The verifier calls hooks on `window.SparkRun.debug`, which mirrors `sim.debug`. Every hook a criterion calls must exist in `sim.debug`, or the criterion crashes.
- Known hooks include `eatBits(n)`, `clearDrones()`, and `clearDrones` added in M13.
