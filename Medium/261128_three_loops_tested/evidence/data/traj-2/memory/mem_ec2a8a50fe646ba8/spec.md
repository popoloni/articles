# Spec details (SDD v1.2, endless mode OVERFLOW; sections 14, 15, 16, 7.5, 6)

- `SPEC.md` is about 73 KB. Find headings first (`grep -n "^## \|^### " SPEC.md`), then read only the current milestone's sections. Line numbers shift. M16 is `### M16 — Endless views` (near line 569, criteria AC-16.x). Do not edit SPEC.md; stay in the working directory.
- 7.5 is the drone decision rule (M15). An older note called it "7.5 tiles/s scroll speed"; no attempt verified that, so confirm the heading first.
- Endless start (`reset({ mode: 'endless' })`): `gameMode 'endless'`, `lives 1`, `level 1`, `bitsRemaining -1`; 14.10 `endless` fields at start values. `topRow -47`, `viewTop -22`, `bottomRow 0`, `glitchSpeed 2`. Three chunks, first is `S`. Start tile (13, -2), facing up, ready.
- Chunks: 16 rows by 27 columns; chunk 0 is `S`, later ones from `mulberry32(seed + 1000)`. Generation runs after `reset`, every tick, and `debug.setPlayer`. Each chunk logs a `chunk` event.
- Drone markers in templates become `.` tiles and spawn drones (M15). Endless score carries into `highScore` on classic reset (7.11).

M16 view rules (AC-16.1, 16.2, 16.6):
- 2D: `viewTop = player.y - 20`; Spark's centre pixel is Spark's colour even after Spark moves far north.
- Bits drawn at their tiles; every pixel south of the glitch front is red-dominant.
- DOM: `#hud-chain` and `#hud-distance` visible in endless with endless values (`setChain(42)` shows "42"); hidden after a classic reset.

Glitch (M14, 14.1 to 14.4):
- Starts `glitchY` 6, speed 2. Frozen in `ready` and `paused`. Moves 2 tiles in the first 60 `playing` ticks.
- `v = min(6, 2 + 0.25 * floor(playTicks / 600))`; movement per tick `v / 60`.
- Catch-up: while `glitchY - player.y > 20`, the rate is x3; reported `glitchSpeed` is that effective `v` (18 at cap).
- Contact: `glitchY - player.y < 0.5` kills Spark, cause `'glitch'`, ignores `invulnerable`; `lives` becomes 0; game-over path (90 ticks).

Hook contract (M15, 14.10):
- `getState().endless` drone list ordered by `id`, each with `id`.
- `spawnDrone(type, x, y, dir?)` returns the id. `setDrone(id, ...)` in endless; by name in classic.
- Check field names against 14.10 before writing a getter.
