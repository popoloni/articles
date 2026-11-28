# Spec details that were easy to misread (§14, endless mode)

- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`; later chunks come from `mulberry32(seed + 1000)`. Add while `topRow > player.y − 40`. Chunk j covers rows −16j−15 to −16j.
- **Views (§14.8):** 2D shows 29 rows from `viewTop = player.y − 20`.
- **Overload:** 360 ticks. **Chain:** breaks when Spark steps onto an emptied tile; emit `chainBroken` with the length.
- **Turns** happen at tile centres. Walls stop Spark (§5.6). Reversing is allowed.
- **`tileAt`:** `null` for rows with y > 0 and for rows below `glitchY + 2`.
- **Events:** `getState().events` is the last 50, oldest first, cleared only by `reset`. Repeats across ticks are expected.
- **Randomness:** all seeded. `Math.random` is banned (AC-12.5).
- **Best distance (M19):** `sparkrun.bestDistance` in `localStorage`; load at start-up, accept only plain non-negative integers, save on change. Classic high score is `sparkrun.highScore`.

Glitch (§14.4, M14):
- `glitchY` starts at 6, moves only in `playing`, north: `glitchY −= v / 60`.
- `v = min(6, 2 + 0.25 × floor(playTicks / 600))`, ×3 while `glitchY − player.y > 20`.
- `glitchSpeed` in `getState` is the effective `v` including ×3. Re-read §14.4 and §14.10 first.
- No setter for `playTicks`; step ~9600 playing ticks with the glitch frozen to test the cap.
- Contact: `glitchY − player.y < 0.5` kills Spark (`death` `{ cause: 'glitch' }`), ignoring `invulnerable`; game over ~90 ticks later. Passed drones emit `droneLost`.

Drones (§7.3–7.7, M15):
- Spawn from chunk markers with increasing ids.
- Docked drones stay put. Leaving drones move at 4 tiles/s to column 13, up through the gate to (13, 10), then become `active` with `dir = left`.
- Hunter: speed 6.5, target = Spark's tile. Sleeper wakes at Manhattan distance ≤ 6, then chases.
- `spawnDrone`, `clearDrones`, `setDrone(id, …)` must work in endless games (AC-15.1).
