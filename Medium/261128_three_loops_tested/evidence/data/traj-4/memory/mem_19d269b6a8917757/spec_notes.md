# Spec details that were easy to misread (SDD v1.2, sections 6, 11, 14; M18)

- Endless (14): starts with chunks 0-2, `topRow = -47`, chunk 0 = template `S`. Draws use `mulberry32(seed + 1000)`, one per
  chunk. Generation stops when `topRow <= player.y - 40`. Start: `lives` 1, `level` 1, `bitsRemaining` -1, Spark at (13, -2) facing up.
- Spark moves 7.5 tiles/s. Glitch (M14): speed `min(6, 2 + 0.25 * floor(playTicks / 600))`, tripled while
  `glitchY - player.y > 20`. Moves only in `playing`. Contact kill when `glitchY - player.y < 0.5`, ignoring invulnerability.
  `playTicks` counts ticks before the current one.
- Hook contract (6): `freezeDrones` stops drones moving and changing state, but targets are still computed.
  `invulnerable` stops active drones killing Spark. Hook criteria name exact `debug.` / `SparkRun.` identifiers.
- Drone AI (M15): hunter speed 6.5, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps beyond 12, harmless
  on Spark's tile while frozen. Lancer sight 12, charges along a line. Frightened speed 4.
- Endless view (14.8): 2D top = `viewTop = player.y - 20`, 29 rows. Tile (c, y) is centred at
  ((c + 0.5) * ts, (y - viewTop + 0.5) * ts). 2D pickup visuals are undefined; coloured dots were accepted.
- M16 HUD (AC-16.6): `#hud-chain` and `#hud-distance` hidden in classic, visible in endless, driven by `debug.setChain`.
- Chain value (M17): a bit at chain 1 is worth 10, still 10 at chain 64, and 20 at chain 65. Test both sides.
- Overflow (M17, AC-17.5): the event must be announced, not only recorded.
- Projection (11): `depth < 0.05` means no projection. Scatter-to-chase switch at about tick 360 of play (+-1).
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.

M18 power-ups (AC-18.1 to 18.7):
- Loadout default `["laser","freeze","bomb"]`. Check the spec for the fallback on invalid loadouts (duplicates, short
  lists, unknown names).
- Type of each `P` = `loadout[(j + k) % 3]`, in generation (row-major) order. `pickups` lists uncollected pickups on live rows.
- First pickup: power active for 360 `playing` ticks; emits `powerup` and announces the capitalised name. Timer end emits `powerEnd`.
- Pickup while active = big bit: +60 ticks (cap 600), +50 score, chain +1, event `bigBit`.
- Laser: beam follows Spark's direction; a zap scores 100. Magnet: eats bits within distance 3.
- Freeze: drone speed x0.25 in movement and in reported `speed`.
- Stealth, fire and bomb each change the contact rule for an active drone touching Spark.
