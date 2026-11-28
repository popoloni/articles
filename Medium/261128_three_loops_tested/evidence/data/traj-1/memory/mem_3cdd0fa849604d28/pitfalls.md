# Pitfalls that cost verifier passes

## 1. Missing debug hook = whole criterion fails (M13, attempt 1)
- Attempt 1 scored 120/123. AC-13.4, 13.5 and 13.6 crashed with `S.debug.clearDrones is not a function`.
- Cause: the endless work added the world logic but never added `clearDrones` to `sim.debug`.
- Fix (attempt 2): add `clearDrones()` to the `debug` object in `js/sim.js`. In an endless game it empties `drones` and refreshes derived state, with no events and no score. In a classic game it does nothing. `main.js` passes it through automatically.
- Rule: before finishing, list every `debug.*` name that the spec's acceptance criteria and test hooks use, and confirm each one exists in `sim.js`. Do not assume it.

## 2. Self-checks can pass while the verifier fails
- Attempt 1's own harness reported all M13 checks passing, yet the verifier crashed on three of them. The harness never called `clearDrones`.
- Self-checks must exercise the same hook names and call paths as the acceptance criteria, not just the feature logic.

## 3. Test-script mistakes that look like game bugs
- Attempt 1 expected wrong counts: it ate 232 collectibles where the test needed 233, and expected 419 overload ticks where 420 is correct on the tick the core is eaten. Re-derive expected values from the spec before blaming the game.
- Calling `setView` on the wrong object (it is `SparkRun.view3d.setView`) gave `TypeError`. Check the object path against main.js.

## 4. Movement tests blocked by walls
- Spark's start column hits a wall at y = -6 in template S. Keep movement checks short, or they will stop early and look like failures.
