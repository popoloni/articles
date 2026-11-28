# Codebase map (SPARK RUN browser game)

- `index.html` loads scripts in order; `js/endless-data.js` must load BEFORE `js/sim.js`.
- `js/sim.js` (~800+ lines): classic IIFE, no DOM, no wall-clock time. Holds MAZE, `reset(opts)`, tick logic, `debug` object, state snapshot, and endless code.
  - `reset({ mode: 'endless' })` -> `gameMode:'endless'`, lives 1, level 1, `bitsRemaining:-1`, `endless` object (fields per SPEC 14.10).
  - Classic `reset()` -> `gameMode:'classic'`, `endless:null`.
  - Endless state lives in `s.endless`; a module-level `ENDLESS` flag makes shared helpers (wrapping, tile lookup) endless-aware.
  - Chunk generation runs after every tick and every reset, using `mulberry32(seed + 1000)`; chunk 0 is template `S`; emit `chunk` events. Chunks are only added, never discarded.
  - Spark starts at (13,-2) facing up; classic movement speed (7.5 tiles/s in an open row).
- `js/endless-data.js`: data only. `TEMPLATES` S, A–F, each 16 rows x 27 chars, row 0 = northernmost. Generated from SPEC text; verify row lengths with a script, not by retyping.
- `js/main.js`: IIFE. Wraps every key of `sim.debug` onto `SparkRun.debug` automatically, so adding a function to `sim.debug` exposes it to tests. Also exposes `SparkRun.endless.tileAt`. Has `TEST_MODE` from `?test=1`.
- `js/render.js` and `js/view3d.js`: read `s.tiles` (classic array, stale in endless), `s.drones` (array), `s.bonus`, `s.player`. They do not crash in endless mode but do not draw endless tiles yet (planned for M16).
- Classic drones are fixed (4); `debug.clearDrones()` empties the list only in endless mode and is a no-op in classic.
