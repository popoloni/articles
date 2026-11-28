# Spec details that were easy to misread

- **Finding criteria.** SPEC.md has `## ` and `### M<n> — name` headings. Criteria are `- **AC-n.m** [tag]`, the tag giving the test kind. Grep `AC-20` for one milestone.
- **Chunk templates (§14.11):** 7 (S, A–F), 16 rows × 27 chars. Extract by script. The fence is 3 lines after `Template \`X\`:`, not 2.
- **Chunks:** chunk 0 is `S`; later ones use `mulberry32(seed + 1000)`. Generate while `topRow > player.y - 40`, logging `chunk`. Pickups cycle `loadout[(j+k)%3]`.
- **Glitch speed (§14.2):** `v = min(6, 2 + 0.25·floor(playTicks/600))`, playTicks read before the tick (2.25 first at tick 601). Multiply by 3 while `glitchY - player.y > 20`. Report it with the multiplier.
- **Glitch:** moves only in `playing`. Death: `cause: 'glitch'`, lives 0. `dying` lasts 90 ticks, then `gameOver`.
- **Speed:** Spark moves 0.125 tiles/tick (7.5 tiles/s classic). Tile changes happen at half-tile boundaries, so allow extra ticks.
- **Drones (§15):** hunter 6.5, targets Spark's tile. Sleeper wakes at Manhattan ≤ 6, sleeps beyond 12. Lancer charges at 10 tiles/s along a clear row or column within 12, stops at a wall. Faller 4.
- **Overflow (§14, M17):** chain resets at 256 with an `overflow` event and on-screen `Overflow`. `bestChain` keeps the maximum.
- **Power-ups (§18, M18):** first pickup sets `power = {type, ticksLeft: 360}` and emits `powerup`; timers run only in `playing`. A pickup during a power: +60 ticks (cap 600), +50 score, chain +1, `bigBit`. Ends with `powerEnd`. Laser `beam` runs up to 12 walkable tiles.
- **Endless 2D view (§16):** `viewTop = player.y − 20`, even after Spark goes far north. Pixels south of the glitch front are red-dominant.
- **HUD:** chain and distance HUD hidden in classic, shown in endless. Set chain with `debug.setChain(n)`.
- **Endless shell (§9.1, M19):** title shows `Press E for OVERFLOW (endless)`; ENTER still starts classic. Best line shows only when stored best > 0. Game over shows DISTANCE and SCORE; best saved to `sparkrun.bestDistance`.
- **M20 criteria:** AC-20.1 20,000-tick endless soak; AC-20.2 determinism, including a page-level 3D camera trace; AC-20.3 timing (`step(3600)`); AC-20.5 repeats the AC-12.5 static rules.
