# Power-ups (M18, spec 14, AC-18.x)

Where:
- sim.js: `LOADOUT_TYPES` (laser, freeze, bomb, stealth, fire, magnet), `DEFAULT_LOADOUT`, `validLoadout` (already present in M18 attempt 2).
- sim.js chunk generation (~line 700): each `P` gets `pickupType['x,y'] = loadout[(j+k)%3]`, k = P count in chunk, row-major.
- sim.js `endlessPickups()` (~line 860): live pickups in generation order (chunk 0 first, rows top to bottom). Not a north-first walk.
- Collected pickups become ' ' in the grid. No `pickups` array in internal state.
- view3d.js endless tile loop: `P` drawn at (x, 0.3, y), radius 0.3, colour from `pickupType` via `PICKUP_COL` (laser #f43f5e).

Behaviour:
- First pickup: `power = {type, ticksLeft: 360}`, emits `powerup`, announces the capitalised type.
- Pickup during active power-up: +60 ticks (cap 600), +50 score, +1 chain.
- Paused ticks leave `ticksLeft` unchanged.
- Fire trail needs several moves: Spark takes ~5 ticks to leave a tile.

Verifier-relevant:
- AC-18.7 (3D pickup colour) failed in attempt 1 with 48/48 self-checks passing: view3d.js read `s.endless.pickups`, which exists only in getState. Fixed in attempt 2 by drawing from `pickupType`. Check the real 3D pixel.
- 3D probe: set camera mode before reset, `setPlayer` near the pickup, then tick until the camera glides.

Soak coverage (M20 a1, after the bias fix): a pickup-seeking input over 20,000 ticks (14 games, 13 game-over resets) collected 23 pickups of types freeze, bomb and laser with no tile, topRow or discarded-row violations. Pickup-seeking input is needed to get this coverage.
