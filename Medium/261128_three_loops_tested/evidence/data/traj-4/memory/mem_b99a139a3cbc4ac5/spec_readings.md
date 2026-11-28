# Spec details that were easy to misread

- **Chunk templates (§14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract by script. Each block starts at `Template \`X\`:` and the fence is 3 lines later, not 2 (an off-by-one caused a false mismatch in M13). M15's script confirmed all seven.
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate after each tick while `topRow > player.y - 40`, and log a `chunk` event for each.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **Glitch speed (§14.2):** `v = min(6, 2 + 0.25·floor(playTicks/600))`, using playTicks from before the tick (so 2.25 first appears on tick 601). While `glitchY - player.y > 20`, the multiplier is 3. Report `glitchSpeed` including it. M14 attempt 2 read §14.4 as base `v`, and the verifier expected the effective speed. Follow the verifier.
- **Glitch activity:** moves only in `playing`, not in `ready` or `paused`. Death: `death` event with `cause: 'glitch'`, lives 0. `dying` lasts 90 ticks, then `gameOver`.
- **`debug.setPlayer` returns nothing.** Read position with `getState()`.
- **Speed checks:** measure over a window with no turns or walls (7.5 tiles/s classic).
- **Drone behaviour (§15, M15, verifier 136/136):** hunter speed 6.5, targets Spark's tile. Sleeper wakes at Manhattan distance ≤ 6 and sleeps beyond 12. Lancer is sighted on a clear row or column within 12 tiles, charges at 10 tiles/s, stops at a wall. Faller speed 4.
- **Endless 2D view (§16, AC-16.1/16.2):** `viewTop = player.y − 20`, also after Spark moves far north. Spark's centre pixel is Spark's colour. Every pixel south of the glitch front is red-dominant.
- **Chain and distance HUD (AC-16.6):** `#hud-chain` and `#hud-distance` are hidden in classic and visible in endless. Set the chain with `debug.setChain(n)`.
