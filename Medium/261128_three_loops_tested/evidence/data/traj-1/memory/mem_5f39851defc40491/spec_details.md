# Spec details that were easy to misread (§14, endless mode)

- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`; later chunks come from `mulberry32(seed + 1000)`. Add chunks while `topRow > player.y − 40`. Chunk j covers rows −16j−15 to −16j.
- **Overload:** lasts 360 ticks in endless.
- **Bit values:** 10/20/30/40 by band (M17 scored a bit as 40 in its check).
- **Chain:** breaks when Spark steps onto an emptied tile. Emit `chainBroken` with the chain length.
- **Overflow (M17):** when eating a bit takes `chain` to 256, `overflow()` runs right after the bit's score. It destroys every drone for +100 each, increments `overflows`, sets `chain` to 0, emits `overflow` with `{ drones, overflows }`, and announces `Overflow`. `bestChain` stays at 256 (observed). Verifier: 147/147.
- **Turns** happen at tile centres. Walls stop Spark (§5.6). Reversing is allowed.
- **`tileAt`:** `null` for rows with y > 0, and for rows below `glitchY + 2` (discarded by the glitch).
- **Randomness:** all seeded. `Math.random` is banned (AC-12.5).

Glitch (§14.4, M14):
- `glitchY` starts at 6, moves only in `playing`, north: `glitchY −= v / 60`.
- `v = min(6, 2 + 0.25 × floor(playTicks / 600))`, ×3 while `glitchY − player.y > 20` (catch-up).
- `glitchSpeed` in `getState` is the effective `v` including ×3 (the form that passed in M14 attempt 3). Re-read §14.4 and §14.10 before editing.
- No setter for `playTicks`. To test the cap, step ~9600 playing ticks with the glitch frozen during warm-up.
- Contact: when `glitchY − player.y < 0.5`, Spark dies (lives 0, `death` `{ cause: 'glitch' }`), ignoring `invulnerable`; gameOver ~90 ticks later.
- Drones the glitch passes emit `droneLost`.

Drones (§14.4, §7.3–7.7, M15):
- Spawn from chunk markers with increasing ids; `drones` ordered by `id`.
- Classic rules reused. Docked drones stay put. Leaving drones move at 4 tiles/s to column 13, up through the gate to (13, 10), then become `active` with `dir = left` (§7.3).
- Hunter: speed 6.5, target = Spark's tile (rule 7.5). Sleeper wakes at Manhattan distance ≤ 6, then chases.
- `spawnDrone`, `clearDrones`, `setDrone(id, …)` must work in endless games (AC-15.1).
