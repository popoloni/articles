# Spec details that were easy to misread

- **Chunk templates (§14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract by script. Each block starts at `Template \`X\`:` and the fence is 3 lines later, not 2 (an off-by-one caused a false mismatch in M13).
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate while `topRow > player.y - 40`, logging a `chunk` event each time. Pickups follow the loadout cycle `loadout[(j+k)%3]`.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **Glitch speed (§14.2):** `v = min(6, 2 + 0.25·floor(playTicks/600))`, with playTicks taken before the tick (2.25 first appears on tick 601). While `glitchY - player.y > 20`, the multiplier is 3. Report `glitchSpeed` including it.
- **Glitch activity:** moves only in `playing`. Death: `death` event with `cause: 'glitch'`, lives 0. `dying` lasts 90 ticks, then `gameOver`.
- **`debug.setPlayer` returns nothing.** Read position with `getState()`.
- **Speed checks:** Spark moves 0.125 tiles per tick (7.5 tiles/s classic). Tile changes happen at half-tile boundaries, so allow extra ticks.
- **Drones (§15, M15, verifier 136/136):** hunter speed 6.5, targets Spark's tile. Sleeper wakes at Manhattan distance ≤ 6, sleeps beyond 12. Lancer is sighted on a clear row or column within 12 tiles, charges at 10 tiles/s, stops at a wall. Faller speed 4.
- **Overflow and chain (§14, M17, verifier 147/147):** chain resets to 0 at 256 with an `overflow` event and the on-screen text `Overflow`. `bestChain` keeps the maximum.
- **Power-ups (§18, M18, verifier 154/154 on first attempt):** the first pickup sets `power = {type, ticksLeft: 360}` and emits `powerup`. Timers run only on `playing` ticks. A pickup during an active power is a big bit: +60 ticks capped at 600, +50 score, chain +1, `bigBit`. Power ends with `powerEnd`. Laser `beam` runs up to 12 walkable tiles.
- **Endless 2D view (§16, AC-16.1/16.2):** `viewTop = player.y − 20`, also after Spark moves far north. Every pixel south of the glitch front is red-dominant.
- **Chain and distance HUD (AC-16.6):** `#hud-chain` and `#hud-distance` are hidden in classic and visible in endless. Set the chain with `debug.setChain(n)`.
- **Endless shell (§14/§9.1, M19, verifier 160/160 on attempt 1):** the title lists `Press E for OVERFLOW (endless)`, while ENTER still starts classic. The best-distance line shows only when the stored best is above 0. Game over shows DISTANCE and SCORE, and the best is saved to `sparkrun.bestDistance`.
