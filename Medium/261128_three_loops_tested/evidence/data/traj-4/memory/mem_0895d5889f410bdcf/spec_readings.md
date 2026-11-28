# Spec details that were easy to misread

- **Chunk templates (SPEC §14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract them by script. Each block starts at a line `Template \`X\`:` and the fence is 3 lines later (not 2). An off-by-one gave a false "template mismatch" in M13 attempt 2. In M15 a script confirmed all seven match the spec.
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate after every tick while `topRow > player.y - 40`, and log a `chunk` event for each.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **Glitch speed (§14.2):** base `v = min(6, 2 + 0.25·floor(playTicks/600))`. The formula uses playTicks from before the tick, so the first 2.25 appears on tick 601, not 600. While `glitchY - player.y > 20`, the catch-up multiplier is 3. The reported `glitchSpeed` must include it.
- **Spec tension on glitchSpeed:** M14 attempt 2 read §14.4 as reporting base `v`. The verifier expected the effective speed (×3 during catch-up) and that passed. Follow the verifier.
- **Glitch activity:** the glitch moves only in `playing`, not in `ready` or `paused`.
- **Ready phase:** lasts 120 ticks before `playing`. Step through it before testing glitch or movement.
- **Glitch death:** a `death` event with `cause: 'glitch'` and lives 0. `dying` lasts 90 ticks, then `gameOver`.
- **`debug.setPlayer` returns nothing.** Read the position with `getState()` afterwards.
- **Speed checks:** measure over a window with no turns or walls (7.5 tiles/s for classic). A wrong window caused an M13 check to fail, not the sim.
- **Endless drone behaviour (M15, §15; verifier 136/136):** hunter speed 6.5, targeting Spark's tile. Sleeper wakes at Manhattan distance ≤ 6 and sleeps beyond 12. Lancer is sighted along a clear row or column within 12 tiles, charges at 10 tiles/s, and stops at a wall. Faller moves at speed 4.
