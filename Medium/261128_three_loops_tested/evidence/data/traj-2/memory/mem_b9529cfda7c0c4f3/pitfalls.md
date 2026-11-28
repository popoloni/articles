# Pitfalls that failed the verifier (and near-misses)

## 1. Debug hooks missing (M13 attempt 1: 120/123)
- Verifier crashed on `S.debug.clearDrones is not a function` (AC-13.4, 13.5, 13.6).
- Cause: `window.SparkRun.debug` is generated only from keys that exist on `sim.debug` (main.js wrap loop). The hook was never defined.
- Fix (attempt 2): add `clearDrones()` to `sim.debug`. In endless mode it empties `drones` and refreshes derived state, with no events and no score. In classic mode it is a no-op, because classic keeps its four drones (spec 6).
- Rule: every debug function a criterion calls must exist on `sim.debug` before the run. Grep the spec and the verifier's calls against `sim.debug` keys.

## 2. Self-checks that passed but missed the real surface
- M13 attempt 1 said "all checks pass" while the verifier still failed. Its checks never called the debug hooks the verifier uses.
- Check the public hook surface (`window.SparkRun.*`) against what the criteria call, not just the game behaviour.

## 3. Test-script geometry errors (not game bugs)
- Spark stops at the column-13 wall (row -5), so a 4-tick window never reaches bits at (13,-3). Use the real maze geometry and enough ticks.
- M14: a glitch set directly with `setGlitch` must be placed relative to Spark (glitch starts south, i.e. larger y, and moves toward decreasing y). A test that puts it in the wrong place kills Spark at once, which looks like a game bug but is not. Before reading a result, trace per tick (print tick, phase, glitchY, Spark y) to tell test error from game error.
- M14: when a long schedule test needs Spark alive, keep the glitch a set distance behind Spark each tick rather than setting one far-off value.
- Determinism checks across pages fail if `highScore` (persisted via localStorage) differs. Exclude `highScore` or use fresh browser state.

## 4. Renderer crash in endless mode
- view3d.js iterates `s.tiles[r][c]` for all rows. Endless has `tiles = []`, so this throws in 3D. Guard the loop when `gameMode === 'endless'`.
- Verify by rendering 3D during an endless game with random input and checking for page errors.

## 5. Glitch timing ambiguity (M14, passed first try)
- Glitch death goes `die` -> `dying` for 90 ticks -> `gameOver`. Test the full sequence, not only the `death` event.
- Glitch contact still kills with `invulnerable` on (M14 AC-14.3). Do not "fix" that to honour invulnerability.
