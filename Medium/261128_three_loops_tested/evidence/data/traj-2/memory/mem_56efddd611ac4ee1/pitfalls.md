# Pitfalls that failed the verifier (and near-misses)

## 1. Debug hooks missing (M13 attempt 1: 120/123)
- Verifier crashed on `S.debug.clearDrones is not a function` (AC-13.4, 13.5, 13.6).
- Cause: `window.SparkRun.debug` is generated only from keys that exist on `sim.debug` (main.js wrap loop). The hook was never defined.
- Fix: `clearDrones()` on `sim.debug`. Endless: empties `drones`, refreshes derived state, no events, no score. Classic: no-op (classic keeps four drones, spec 6).
- Rule: every debug function a criterion calls must exist on `sim.debug` before the run. Grep the spec and the verifier's calls against `sim.debug` keys.

## 2. Self-checks that passed but missed the real surface
- M13 attempt 1 said "all checks pass" while the verifier still failed; its checks never called the debug hooks the verifier uses.
- Check the public hook surface (`window.SparkRun.*`) against the criteria's calls, not only game behaviour.

## 3. Test-setup geometry errors (not game bugs) — the most common wasted turns
- M13: Spark stops at the column-13 wall (row -5), so a 4-tick window never reached bits at (13,-3). Use real maze geometry and enough ticks.
- M14: a glitch set with `setGlitch` must start relative to Spark (south, i.e. larger y, moving toward decreasing y). Placed wrongly, it kills Spark at once.
- M14: for a long schedule test that needs Spark alive, keep the glitch a set distance behind Spark each tick rather than one far-off value.
- M15: a sleeper placed on Spark's own tile woke immediately; a lancer 24 tiles away was outside its 12-tile sight range. Place test drones outside the trigger radius unless the test is about that trigger.
- Before reading any surprising result, trace per tick (tick, phase, Spark x/y, the actor under test) to separate test error from game error.

## 4. Renderer crash in endless mode
- view3d.js iterates `s.tiles[r][c]` for all rows. Endless has `tiles = []`, so this throws in 3D. Guard the loop when `gameMode === 'endless'`.
- Verify by rendering 3D during an endless game with random input and checking for page errors.

## 5. Glitch timing (M14, passed first try)
- Glitch death goes `die` -> `dying` for 90 ticks -> `gameOver`. Test the full sequence, not only the `death` event.
- Glitch contact still kills with `invulnerable` on (M14 AC-14.3). Do not "fix" that to honour invulnerability.

## 6. Unverified surfaces (M15)
- M15 passed 136/136 without a browser check; its node harness and soak (random input, six seeds, zero bad drone positions, zero exceptions) covered the sim only. Any change that touches rendering or the `SparkRun` hooks still needs a browser check with page-error capture.
