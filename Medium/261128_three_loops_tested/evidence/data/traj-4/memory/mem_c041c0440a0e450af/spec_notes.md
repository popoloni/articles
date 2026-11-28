# Spec details that were easy to misread (SDD v1.2, sections 11 and 14)

- Endless mode (OVERFLOW, section 14) starts with chunks 0-2 and `topRow = -47`. Chunk 0 is template `S`.
- Template sequence uses `mulberry32(seed + 1000)`, one draw per chunk. Chunk generation stops when
  `topRow <= player.y - 40`.
- Endless start: `lives` 1, `level` 1, `bitsRemaining` -1, `gameMode` 'endless'. Spark starts at (13, -2) facing up.
- Spark speed: 7.5 tiles/s. In the first 8 ticks Spark moves about 1 tile; along an open corridor he covers
  7.5 tiles in 60 ticks. Do not confuse this with the glitch speed below.
- Glitch (section 14, M14), as implemented and passing 129/129: speed is `min(6, 2 + 0.25 * floor(playTicks / 600))`
  tiles/s, tripled while `glitchY - player.y > 20`. It moves only in `playing` phase. Contact kill when
  `glitchY - player.y < 0.5`, which ignores invulnerability.
- Projection (section 11 render rules): `depth < 0.05` means no projection. Scatter-to-chase switch is
  about tick 360 of play, within +-1 tick.
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.
- Criterion IDs are grouped by milestone (AC-13.x, AC-14.x). Hook-contract criteria name exact `debug.` /
  `SparkRun.` identifiers; those names must match the spec exactly.
