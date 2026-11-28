# Spec details that were easy to misread (§14, endless mode)

- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`; later chunks come from `mulberry32(seed + 1000)`. Add chunks while `topRow > player.y − 40`. Chunk j covers rows −16j−15 to −16j.
- **Overload:** lasts 360 ticks in endless.
- **Chain:** breaks when Spark steps onto an emptied tile. Emit `chainBroken` with the chain length.
- **Turns** happen at tile centres. Walls stop Spark (§5.6). Reversing is allowed.
- **`tileAt`:** `null` for rows with y > 0, and for rows below `glitchY + 2`.
- **Randomness:** all seeded. `Math.random` is banned (AC-12.5).

Glitch (§14.4, M14):
- `glitchY` starts at 6, moves only in `playing`, north: `glitchY −= v / 60`.
- `v = min(6, 2 + 0.25 × floor(playTicks / 600))`, ×3 while `glitchY − player.y > 20`.
- `glitchSpeed` in `getState` is the effective `v` including ×3. Re-read §14.4 and §14.10 before editing.
- No setter for `playTicks`. To reach the cap, step ~9600 playing ticks with the glitch frozen.
- Contact: when `glitchY − player.y < 0.5`, Spark dies (`death` `{ cause: 'glitch' }`), ignoring `invulnerable`; gameOver ~90 ticks later. Drones the glitch passes emit `droneLost`.

Drones (§14.4, §7.3–7.7, M15):
- Spawn from chunk markers with increasing ids; `drones` ordered by `id`.
- Docked drones stay put. Leaving drones move at 4 tiles/s to column 13, up through the gate to (13, 10), then become `active` with `dir = left` (§7.3).
- Hunter: speed 6.5, target = Spark's tile (rule 7.5). Sleeper wakes at Manhattan distance ≤ 6, then chases.
- `spawnDrone`, `clearDrones`, `setDrone(id, …)` must work in endless games (AC-15.1).

Power-ups (M18):
- Six types: laser, freeze, bomb, stealth, fire, magnet. Default loadout is laser, freeze, bomb; an invalid loadout falls back to the default.
- Pickup type is `loadout[(j + k) % 3]`.
- Collecting a pickup activates it for 360 ticks, emits `powerup` and announces the name.
- A pickup taken while one is active adds 60 ticks (capped at 600), +50 score and +1 chain, and emits `bigBit`.
- The power timer runs only in `playing`; at zero it emits `powerEnd`.
- Stealth changes the hunter's target and stops lancer sighting. Freeze scales drone speeds.
