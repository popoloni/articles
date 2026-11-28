# Spec details that were easy to misread (SDD v1.2, sections 6, 11, 14)

- Endless (section 14) starts with chunks 0-2, `topRow = -47`, chunk 0 = template `S`. Template draws use
  `mulberry32(seed + 1000)`, one per chunk. Generation stops when `topRow <= player.y - 40`.
- Endless start: `lives` 1, `level` 1, `bitsRemaining` -1, `gameMode` 'endless'. Spark starts at (13, -2) facing up.
- Spark moves 7.5 tiles/s (about 1 tile in the first 8 ticks; 7.5 tiles in 60 ticks in an open corridor).
- Glitch (M14, passed 129/129): speed `min(6, 2 + 0.25 * floor(playTicks / 600))` tiles/s, tripled while
  `glitchY - player.y > 20`. Moves only in `playing`. Contact kill when `glitchY - player.y < 0.5`, ignoring invulnerability.
- Speed steps: `playTicks` counts ticks before the current one, so the first 2.25 speed appears on the 601st playing tick.
- Hook contract (section 6): `freezeDrones` means drones neither move nor change state, but targets are still
  computed. `invulnerable` stops active drones from killing Spark.
- Drone AI (M15): hunter speed 6.5, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps beyond 12, and is
  harmless on Spark's tile while frozen. Lancer has a 12-tile sight range and charges along a line. Frightened speed 4.
- Endless views (14.8, M16): 2D canvas shows 29 rows, top = world row `viewTop = player.y - 20`, so Spark sits
  20.5 tiles below the top edge. Tile (c, y) is centred at ((c + 0.5) * ts, (y - viewTop + 0.5) * ts).
- M16 HUD (AC-16.6): `#hud-chain` and `#hud-distance` hidden in classic, visible in endless, driven by `debug.setChain`.
- The spec does not define the 2D look of pickups. M16 used coloured dots and the verifier accepted them.
- Projection (section 11): `depth < 0.05` means no projection. Scatter-to-chase switch is about tick 360 of play (+-1).
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.
- Hook-contract criteria name exact `debug.` / `SparkRun.` identifiers, and they must match the spec exactly.
