# Spec details that were easy to misread

- **Chunk templates (SPEC §14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract them from the spec by script. Each block starts at a line `Template \`X\`:` and the fence is 3 lines later (not 2). An off-by-one here gave a false "template mismatch" in M13 attempt 2.
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate after every tick while `topRow > player.y - 40`, and log a `chunk` event for each.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **Glitch speed (§14.2):** base `v = min(6, 2 + 0.25·floor(playTicks/600))`. The formula uses playTicks from before the tick, so the first 2.25 appears on tick 601, not 600. While `glitchY - player.y > 20`, the catch-up multiplier is 3. The reported `glitchSpeed` must include it (see pitfalls).
- **Spec tension on glitchSpeed:** M14 attempt 2 read §14.4 as saying glitchSpeed reports base `v`. The verifier expected the effective speed (×3 during catch-up), and that passed. Follow the verifier's expectation.
- **Glitch movement units are unresolved.** M14 attempt 1 moved the glitch by `v/60` tiles per tick. M14 attempt 2 described it as moving "by that same value" each tick. Both cannot be right. Check the spec's per-tick formula against the verifier before changing movement.
- **Glitch activity:** the glitch moves only in `playing`, not in `ready` or `paused`.
- **Ready phase:** `ready` lasts 120 ticks before `playing`. Step through it before testing glitch or movement behaviour.
- **Glitch death:** gives a `death` event with `cause: 'glitch'` and lives 0. The `dying` phase lasts 90 ticks, then `gameOver`.
- **`debug.setPlayer` returns nothing.** Read the position with `getState()` afterwards.
- **Speed checks:** measure over a window with no turns or walls (7.5 tiles/s for classic). A wrong measurement window caused an M13 check to fail, not the sim.
