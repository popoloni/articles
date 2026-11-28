# Pitfalls that failed the verifier or cost attempts

Most failures came from a wrong expectation in the agent's own checks, not from the game. This recurred in M13, M14 and M15 (items 1, 5, 6). Derive each expected value from the spec rule and the actual maze or state.

1. Missing debug hook (M13 attempt 1: 120/123). The verifier called `S.debug.clearDrones`, which did not exist, and AC-13.4–13.6 failed. Rule: list every hook name in the spec's test-hook section, and call each one through `S.debug.<name>` (or the public API) in a check. Do not trust a code read.

2. Endless score leaking into classic (M13 attempt 1). Raising the endless score also raised `highScore`. Fix: guard `updateHigh`; track endless progress in `bestDistance`. Rule: after endless play, a classic reset must equal a fresh classic reset in every field.

3. Template parser off by one: every template showed DIFF. Fix: find the "Template `X`:" line, skip past the opening fence, then read until the closing fence. Check 27 columns and 16 rows each.

4. Derived values must match the tick (M14 attempt 1: 128/129). `glitchSpeed` reported base speed 2 instead of the ×3 value. Rule: any speed or distance field in getState must be the value the tick applied.

5. Self-check passed but the verifier failed (M14 attempt 1). The executor declared M14 done from its own Node checks. Rule: check each AC's exact observable field before claiming completion.

6. Harness mistakes in M15 attempt 1 (all four failing checks were harness errors):
   - Called `S.clearDrones` instead of `S.debug.clearDrones`.
   - Expected a hunter to reach a pinned Spark from one tile away. Place it on Spark's tile.
   - Expected a faller to ignore the wall below it. Work the 7.5 rule step by step against the maze.
   - The glitch crept up through earlier sections and killed Spark. Reset fresh before each section.

7. Maze and timing: check the maze before asserting a tile (e.g. (1,0) is `.`, not a wall). A wall at (13,-6) stops Spark at y=-5. At 7.5 tiles/s, measure 1 tile over 8 ticks. Freeze the glitch (`freezeGlitch`) for speed tests; long runs let it catch Spark.
