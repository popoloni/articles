# Pitfalls that failed the verifier

## 1. Debug hooks missing (M13 attempt 1: 120/123)
- Verifier crashed on `S.debug.clearDrones is not a function` (AC-13.4, 13.5, 13.6).
- Cause: `window.SparkRun.debug` is generated only from keys that exist on `sim.debug` (main.js wrap loop). The hook was never defined.
- Fix (attempt 2): add `clearDrones()` to `sim.debug`. In endless mode it empties `drones` and refreshes derived state, with no events and no score. In classic mode it is a no-op, because classic keeps its four drones (spec 6).
- Rule: every debug function a criterion calls must exist on `sim.debug` before the run. Grep the spec and the verifier's calls against `sim.debug` keys.

## 2. Self-checks that passed but missed the real surface
- Attempt 1 said "all checks pass" while the verifier still failed. Its checks never called the debug hooks the verifier uses.
- Check the public hook surface (`window.SparkRun.*`) against what the criteria call, not just the game behaviour.

## 3. Test-script geometry errors (not game bugs)
- Spark stops at a wall (column 13, row -6), so a 4-tick window never reaches the bits at (13,-3). Use the real maze geometry and enough ticks.
- Determinism checks across pages fail if `highScore` (persisted via localStorage) differs. Exclude `highScore` or use fresh browser state.

## 4. Renderer crash in endless mode
- view3d.js iterates `s.tiles[r][c]` for all rows. Endless has `tiles = []`, so this throws in 3D. Guard the loop when `gameMode === 'endless'`.
- Verify by rendering 3D during an endless game with random input and checking for page errors.
