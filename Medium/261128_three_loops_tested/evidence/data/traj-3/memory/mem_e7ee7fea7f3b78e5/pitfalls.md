# Pitfalls that made the verifier fail

1. **Missing debug hook crashes the whole test group.** Attempt 1 passed 120/123; AC-13.4, 13.5 and 13.6 crashed with `S.debug.clearDrones is not a function`. The verifier calls hooks through `SparkRun.debug`, which `main.js` copies from `sim.debug`. Adding the method to `sim.js` alone is not enough to be safe: check that `main.js` forwards it. Attempt 2 added `clearDrones()` to `sim.debug` (no-op in classic mode, empties drones in endless) and reached 123/123.
   - Self-check: before finishing, grep the verifier-facing names in the SPEC (section 11 acceptance criteria and §14 hooks) and confirm each exists on `sim.debug` and on `SparkRun.debug`.

2. **Renderers crash in endless mode.** Endless has no `s.tiles`. Guard every direct `s.tiles[r][c]` read in `render.js` and `view3d.js`, not only one of them.

3. **Test-author mistakes look like game bugs.** Attempt 1 saw failures that were its own test's fault:
   - Expecting Spark to move the full distance through a wall (column 13 has a wall at row −6 in template S, so Spark stops at −5).
   - Reading speed from a Spark that had already stopped. Set the position and step once, then measure.
   - `debug.eatBits` returns nothing; read state after calling it.
   - Resetting with `phase:'playing'` and then asserting `ready`.
   Choose open rows/columns and read the state fresh before judging a failure.

4. **Classic regression after endless.** A classic `reset()` after an endless game must return exactly the classic start state. Attempt 1 let endless scores update `highScore`, which showed up as the only difference in its comparison. Attempt 2 stopped endless games from writing `highScore`, and the verifier passed. Keep the classic reset path independent of endless state.
