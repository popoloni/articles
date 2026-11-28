# Spec details that were easy to misread (§14, endless mode)

Start and chunks:
- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`; later chunks come from `mulberry32(seed + 1000)`. Add chunks while `topRow > player.y − 40`. Chunk j covers rows −16j−15 to −16j.
- **`tileAt`:** `null` for rows with y > 0, and for rows below `glitchY + 2` (discarded by the glitch).
- **Overload:** lasts 360 ticks in endless.
- **Chain:** breaks when Spark steps onto an emptied tile. Emit `chainBroken` with the chain length.
- **Turns** happen at tile centres. Walls stop Spark (§5.6). Reversing is allowed.
- **Randomness:** all seeded. `Math.random` is banned (AC-12.5).

Glitch (§14.4, M14):
- `glitchY` starts at 6, moves only in `playing`, north: `glitchY −= v / 60`.
- `v = min(6, 2 + 0.25 × floor(playTicks / 600))`, ×3 while `glitchY − player.y > 20` (catch-up).
- `glitchSpeed` in `getState` is the effective `v` including ×3 (the form that passed in M14 attempt 3). Re-read §14.4 and §14.10 before editing.
- No setter for `playTicks`. To test the cap, step ~9600 playing ticks with the glitch frozen during warm-up.
- Contact: when `glitchY − player.y < 0.5`, Spark dies (lives 0, `death` `{ cause: 'glitch' }`), ignoring `invulnerable`. gameOver comes ~90 ticks later.
- Drones the glitch passes emit `droneLost`.

Drones (§14.4, §7.3–7.7, M15):
- Spawn from chunk markers with increasing ids. `drones` is ordered by `id`.
- Classic rules are reused. Docked drones stay put. Leaving drones move at 4 tiles/s to column 13, up through the gate to (13, 10), then become `active` with `dir = left` (§7.3).
- Hunter: speed 6.5, target = Spark's tile (rule 7.5). Sleeper wakes at Manhattan distance ≤ 6, then chases.
- `spawnDrone`, `clearDrones` and `setDrone(id, …)` must work in endless games (AC-15.1).

Endless views (M16):
- The HUD shows chain and distance only in endless. Classic hides both (AC-16.6).
- 2D: the view is `viewTop = player.y − 20`. Pickups are drawn in their colours. Every pixel south of the glitch front is red. Sleeping sleepers draw dark.
- 3D: the endless `top` camera target is (13, 30, pz − 6) with fov 50. Spark is hidden in `first` camera mode.
