# Spec details (SDD v1.2, endless mode OVERFLOW, section 14)

- `SPEC.md` is about 73 KB. Read the sections for the current milestone with offset/limit. For M13 these are 14.1 to 14.3, 14.10, 14.11, plus section 6 for classic drones. Do not edit SPEC.md.
- Endless start (`reset({ mode: 'endless' })`): `gameMode: 'endless'`, `lives: 1`, `level: 1`, `bitsRemaining: -1`. The `endless` object has every 14.10 field at its starting value.
- Endless start geometry: `topRow -47`, `viewTop -22`, `bottomRow 0`, `glitchSpeed 2`. Three chunks at start, first chunk is `S`. Start tile (13, -2), facing up, ready state.
- Chunks: 16 rows by 27 columns each. Chunk 0 is `S`. Later chunks come from `mulberry32(seed + 1000)`. Same seed gives same output, different seeds differ.
- Generation runs after `reset`, after every tick, and after `debug.setPlayer`. Each generated chunk logs a `chunk` event. Keep `topRow` at -47 with three chunks present.
- Drone markers in endless templates become `.` tiles.
- Walls stop movement. Eating bits adds score.
- Endless score carries into `highScore` after a classic reset (7.11).
- Not verified by either attempt: the 7.5 tiles/s scroll speed. Write an explicit check for it in future milestones.
