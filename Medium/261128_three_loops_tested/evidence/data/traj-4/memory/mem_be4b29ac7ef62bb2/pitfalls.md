# Pitfalls that failed the verifier or cost attempts

1. Missing debug hook methods (M13, attempt 1: 120/123). The verifier called `S.debug.clearDrones` and the test crashed with "is not a function" (AC-13.4, 13.5, 13.6). The executor had reported success. Fix: add `clearDrones` to `sim.debug` (attempt 2 then passed 123/123).
   Rule: before finishing, list every debug/hook name the spec's test-hook section mentions and confirm each one exists on `sim.debug` or the public API. Run a check that calls each one; do not rely on the code reading correctly.

2. Endless score leaking into classic high score (found in attempt 1). Raising the endless score also raised `highScore`, so a classic reset after endless play differed from a fresh page (breaks AC-13.7 and AC-20.4). Fix: guard `updateHigh` so endless scores never touch `highScore`. Track endless progress in `bestDistance`.
   Rule: after endless play, a classic reset must equal a fresh classic reset in every field. Diff the two states.

3. Template parser off by one. A parser started at the opening fence and captured it, so every template showed a DIFF. Fix: find the "Template `X`:" line, skip to the fence, step past it, then read rows until the closing fence. Verify all 27-character rows and 16 rows per template.

4. Derived values must report what the tick used (M14, attempt 1: 128/129). The catch-up ×3 moved the glitch correctly, but `glitchSpeed` returned the base speed (6 expected 18 in the verifier's case; base 2 was reported). Attempt 2 fixed it by reporting `v × mult` for the tick. Rule: any speed/distance field exposed through getState must match the value actually applied in the tick.

5. Own harness said "passes" while the verifier failed (M14, attempt 1). The executor concluded "M14 already passes; no changes" from its own Node checks, but the verifier found AC-14.2. Rule: a self-check written from your own reading of the spec is not the verifier. Check every AC's exact observable field, and do not claim completion until the field-level expectation is matched.

6. Wrong expectations in your own tests, not the game. Check the maze before asserting tile values (e.g. (1,0) is a bit `.`, not a wall). A wall at column 13, row -6 stops Spark at y=-5, so measure speed over a clear corridor. At 7.5 tiles/s, measure over 8 ticks to get exactly 1 tile. During long runs the glitch can catch Spark, so freeze it (`freezeGlitch`) for speed measurements and place it just behind Spark for kill tests.
