# Spec details (SDD v1.2, endless mode OVERFLOW)

- `SPEC.md` is about 73 KB. Find headings first (`grep -n "^## \|^### " SPEC.md`), then read only the current milestone's sections. Do not edit SPEC.md; stay in the working directory.
- Milestone headings: `### M16 — Endless views` (~569), `### M17 — Chains and the overflow` (~578). Criteria are `AC-N.x`.
- 7.5 is the drone decision rule (M15). An old note called it "scroll speed"; confirm the heading first.
- Endless start (`reset({ mode: 'endless' })`): `gameMode 'endless'`, `lives 1`, `level 1`, `bitsRemaining -1`, `topRow -47`, `viewTop -22`, `bottomRow 0`, `glitchSpeed 2`. Three chunks, first is `S`. Start tile (13, -2), facing up, ready.
- Chunks are 16 rows by 27 columns. Chunk 0 is `S`; later ones use `mulberry32(seed + 1000)`. Generation runs after `reset`, every tick, and after `debug.setPlayer`. Each chunk logs a `chunk` event. Drone markers become `.` tiles and spawn drones.
- Endless score carries into `highScore` on classic reset (7.11).

M16 view rules (AC-16.1, 16.2, 16.6):
- 2D: `viewTop = player.y - 20`; Spark's centre pixel stays Spark's colour even far north.
- Every pixel south of the glitch front is red-dominant.
- DOM: `#hud-chain` and `#hud-distance` visible in endless with endless values (`setChain(42)` shows "42"); hidden after a classic reset.

Glitch (M14, 14.1 to 14.4):
- Starts `glitchY` 6, speed 2. Frozen in `ready` and `paused`. Moves 2 tiles in the first 60 `playing` ticks.
- `v = min(6, 2 + 0.25 * floor(playTicks / 600))`; movement per tick `v / 60`.
- Catch-up: while `glitchY - player.y > 20`, rate is x3. Reported `glitchSpeed` is the effective `v` (18 at cap).
- Contact: `glitchY - player.y < 0.5` kills Spark, cause `'glitch'`, ignores `invulnerable`; `lives` becomes 0; game-over path (90 ticks).

Chains and overflow (M17, 14.6 and AC-17.x):
- AC-17.1: `chain` counts bits. Bit value is 10, 20, 30 or 40 by chain band (64-bit bands, 14.6).
- AC-17.2: entering an empty tile breaks the chain (`chainBroken` event carries its length). Cores and pickups neither add to nor break it. Pickups do not exist in the sim until M18.
- Overflow (M17): each destroyed drone counts once and adds 100; the `overflow` event carries the `drones` count; `#announcer` says "Overflow" (via `onEvent`).
- Chain state resets with the endless state (`newEndlessState`).

Hook contract (M15, 14.10):
- `getState().endless` drone list ordered by `id`, each with `id`.
- `spawnDrone(type, x, y, dir?)` returns the id. `setDrone(id, ...)` in endless; by name in classic.
- Check field names against 14.10 before writing a getter.
