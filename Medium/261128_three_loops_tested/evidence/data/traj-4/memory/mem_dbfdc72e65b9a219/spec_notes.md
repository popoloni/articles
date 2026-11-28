# Spec details that were easy to misread (SDD v1.2, sections 6, 11, 14)

- Endless (14): starts with chunks 0-2, `topRow = -47`, chunk 0 = template `S`. Draws use `mulberry32(seed + 1000)`, one per chunk.
  Generation stops when `topRow <= player.y - 40`. Start: `lives` 1, `level` 1, `bitsRemaining` -1, Spark at (13, -2) facing up.
- Spark moves 7.5 tiles/s (7.5 tiles in 60 ticks in an open corridor).
- Glitch (M14, 129/129): speed `min(6, 2 + 0.25 * floor(playTicks / 600))`, tripled while `glitchY - player.y > 20`.
  Moves only in `playing`. Contact kill when `glitchY - player.y < 0.5`, ignoring invulnerability.
- `playTicks` counts ticks before the current one: the first 2.25 speed appears on the 601st playing tick.
- Hook contract (6): `freezeDrones` stops drones moving and changing state, but targets are still computed.
  `invulnerable` stops active drones killing Spark.
- Drone AI (M15): hunter speed 6.5, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps beyond 12, harmless
  on Spark's tile while frozen. Lancer sight 12, charges along a line. Frightened speed 4.
- Endless view (14.8, M16): 2D shows 29 rows, top = `viewTop = player.y - 20`. Tile (c, y) is centred at
  ((c + 0.5) * ts, (y - viewTop + 0.5) * ts).
- M16 HUD (AC-16.6): `#hud-chain` and `#hud-distance` hidden in classic, visible in endless, driven by `debug.setChain`.
- Chain value (M17, 147/147): a bit at chain 1 is worth 10, still 10 at chain 64, and 20 at chain 65. Test both sides of 64/65.
- Overflow (M17, AC-17.5): the event must be announced, not only recorded.
- The spec does not define 2D pickup visuals; coloured dots (M16) were accepted.
- Projection (11): `depth < 0.05` means no projection. Scatter-to-chase switch at about tick 360 of play (+-1).
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.
- Hook-contract criteria name exact `debug.` / `SparkRun.` identifiers. Match the spec spelling.
