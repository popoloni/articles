# Spec details that were easy to misread (SDD v1.2, sections 11 and 14)

- Endless mode (OVERFLOW, section 14) starts with chunks 0-2 and `topRow = -47`. Chunk 0 is template `S`.
- Template sequence uses `mulberry32(seed + 1000)`, one draw per chunk. Chunk generation stops when
  `topRow <= player.y - 40`.
- Endless start: `lives` 1, `level` 1, `bitsRemaining` -1, `gameMode` 'endless'. Spark starts at (13, -2) facing up.
- Speed: 7.5 tiles/s. In the first 8 ticks Spark moves about 1 tile, and along an open corridor 7.5 tiles in 60 ticks.
- Projection (section 11 render rules): `depth < 0.05` means no projection. Scatter-to-chase switch is
  about tick 360 of play, within +-1 tick.
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.
