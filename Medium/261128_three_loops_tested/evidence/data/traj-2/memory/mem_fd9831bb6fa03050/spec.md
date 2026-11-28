# Spec details (SDD v1.2, endless mode OVERFLOW, sections 14 and 6)

- `SPEC.md` is about 73 KB. Read only the sections for the current milestone with offset/limit. M13 used 14.1 to 14.3, 14.10, 14.11 and section 6. M14 used section 14 (14.4 for the glitch speed formula) and 6.
- Do not edit SPEC.md.
- Endless start (`reset({ mode: 'endless' })`): `gameMode: 'endless'`, `lives: 1`, `level: 1`, `bitsRemaining: -1`. The `endless` object has every 14.10 field at its starting value.
- Endless start geometry: `topRow -47`, `viewTop -22`, `bottomRow 0`, `glitchSpeed 2`. Three chunks at start, first chunk is `S`. Start tile (13, -2), facing up, ready state.
- Chunks: 16 rows by 27 columns each. Chunk 0 is `S`. Later chunks come from `mulberry32(seed + 1000)`. Same seed gives same output, different seeds differ.
- Generation runs after `reset`, after every tick, and after `debug.setPlayer`. Each generated chunk logs a `chunk` event. Keep `topRow` at -47 with three chunks present.
- Drone markers in endless templates become `.` tiles.
- Walls stop movement. Eating bits adds score.
- Endless score carries into `highScore` after a classic reset (7.11).

Glitch (M14, sections 14.1 to 14.4):
- Starts at `glitchY` 6 with speed 2. Does not move in `ready` or `paused`. Moves 2 tiles in the first 60 `playing` ticks.
- Speed `v = min(6, 2 + 0.25 * floor(playTicks / 600))`. Movement per tick is `v / 60`.
- Catch-up: while `glitchY - player.y > 20`, the rate is tripled. The reported `glitchSpeed` is this effective `v`, so it can read 18 at the cap.
- Contact: when `glitchY - player.y < 0.5`, Spark dies with cause `'glitch'`. This ignores `invulnerable`. The death event carries `cause`, `lives` becomes 0, and the existing dying to gameOver path runs (90 ticks).

Not verified by either attempt: the 7.5 tiles/s scroll speed. Write an explicit check for it in future milestones.
</content>
