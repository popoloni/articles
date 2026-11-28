# Pitfalls that failed the verifier or cost attempts

1. Missing debug hook methods (M13, attempt 1: 120/123). The verifier called `S.debug.clearDrones` and the test crashed with "is not a function" (AC-13.4, 13.5, 13.6). The executor had reported success. Fix: add `clearDrones` to `sim.debug` (attempt 2 then passed 123/123).
   Rule: before finishing, list every debug/hook name the spec's test-hook section mentions and confirm each one exists on `sim.debug` or the public API. Run a check that calls each one; do not rely on the code reading correctly.

2. Endless score leaking into classic high score (found in attempt 1). Raising the endless score also raised `highScore`, so a classic reset after endless play differed from a fresh page (breaks AC-13.7 and AC-20.4). Fix: guard `updateHigh` so endless scores never touch `highScore`. Track endless progress in `bestDistance`.
   Rule: after endless play, a classic reset must equal a fresh classic reset in every field. Diff the two states.

3. Template parser off by one. A parser started at the opening fence and captured it, so every template showed a DIFF. Fix: find the "Template `X`:" line, skip to the fence, step past it, then read rows until the closing fence. Verify all 27-character rows and 16 rows per template.

4. Wrong expectations in your own tests, not the game. Check the maze before asserting tile values (e.g. (1,0) is a bit `.`, not a wall). A wall at column 13, row -6 stops Spark at y=-5, so measure speed over a clear corridor. At 7.5 tiles/s, measure over 8 ticks to get exactly 1 tile.
