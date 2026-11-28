# SPARK RUN codebase (workspace root)

- `SPEC.md`: the spec. Read-only. About 73 KB, so read it in ranges with offset/limit. Acceptance criteria are in §11. Endless mode is §14 (added in SDD v1.2, milestones M13–M20).
- `index.html`: loads scripts with `defer`. Order matters: `js/endless.js` must load before `js/sim.js`.
- `js/sim.js` (~800 lines): simulation, IIFE, no DOM, no wall clock. Holds the classic MAZE, `mulberry32`, `speedTable`, `modeSchedule`, overload, `tickOnce`, `reset`, `getState`, and the `debug` helper object (`S.debug.*` in verifier errors).
- `js/endless.js` (added in M13): the 7 chunk templates S, A, B, C, D, E, F (27 columns × 16 rows, §14.11), a seeded generator, and loadout rules. Pure data and functions.
- `js/main.js`: real-time loop, input, HUD, overlay, 3D controls, and the test hook. `TEST_MODE` is on when the URL has `test=1`. It exposes `SparkRun.endless.tileAt`.
- `js/render.js`, `js/view3d.js`: read only the classic `s.tiles` and `s.drones`. Endless state is not drawn by these.
- `js/audio.js`: audio.

Reset and state:
- `reset({ mode: 'endless' })` starts an endless game. A plain `reset()` starts a classic game.
- `getState()` returns `gameMode`, plus an `endless` object (or `null` in classic). In M13 the `endless` object has 17 fields: beam, bestChain, bestDistance, bottomRow, chain, chunks, distance, fire, glitchSpeed, glitchY, loadout, overflows, pickups, playTicks, power, topRow, viewTop.
- When you add a field to a state object, initialise it. In M13, `distance` was never initialised and stayed `undefined`.
