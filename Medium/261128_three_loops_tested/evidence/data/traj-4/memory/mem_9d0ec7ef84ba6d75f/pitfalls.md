# Pitfalls that failed the verifier or cost attempts

Most failures were wrong expectations in the agent's own checks, not game bugs. Derive each expected value from the spec rule and the real maze or state.

1. Missing debug hook (M13 attempt 1: 120/123). `S.debug.clearDrones` did not exist. Call every hook named in the spec's test-hook section through `S.debug.<name>`; do not trust a code read.
2. Template parser off by one: every template showed DIFF. Skip the opening fence after "Template `X`:", read to the closing fence, check 27x16.
3. Derived values must match the tick (M14 attempt 1: 128/129). `glitchSpeed` showed base 2, not ×3. Any speed or distance in getState must be the value the tick applied.
4. Self-check passed, verifier failed (M14 attempt 1). Check each AC's exact observable field before claiming done.
5. Harness errors in M15 attempt 1 (the agent's own checks; verifier passed): wrong hook path (`S.clearDrones`); hunter placed one tile away from pinned Spark (put it on Spark's tile); faller wall-step expectation (work the 7.5 rule against the maze); glitch crept up and killed Spark (reset fresh per section).
6. Maze and timing: check the maze before asserting a tile ((1,0) is `.`; wall at (13,-6) stops Spark at y=-5). Measure speed over 8 ticks at 7.5 tiles/s. Freeze the glitch for speed tests.
7. Full-file rewrite caused a classic regression (M16): classic bit loop read static MAZE, so eaten bits reappeared. Classic reads `s.tiles`, endless reads `s.endless.grid`. Prefer targeted Edits; diff classic after any rewrite.
8. HUD id missing from index.html (M16: `#hud-chain`, `#hud-distance`). Grep index.html before wiring main.js to an id.
9. Earlier suites not rerun (M16, M17). Run the classic-after-endless diff and the 3000-tick classic compare on every milestone.
10. Re-implementing existing logic (M17): chain bands and break were already in `endlessEat`; only overflow at 256 was new. Grep for the feature first.
11. Bad fixture (M17 attempt 1): the chain-break case picked a bit with no empty neighbour. Eat one bit first to make an empty tile, then walk Spark into it tick by tick.
12. `debug.setChain(n)` only sets the number; it does not fire overflow. Trigger overflow by eating the bit that reaches 256.
