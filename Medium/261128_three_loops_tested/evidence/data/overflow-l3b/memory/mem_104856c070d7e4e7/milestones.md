# Milestone notes (spec: SPEC.md in the working directory)

Read section 11 for the acceptance criteria of the milestone and section 14 for endless rules. Section 6 is the hook contract.

- **M13 (endless world), accepted 123/123 on attempt 2.** `reset({mode:'endless'})` gives one life, level 1, `bitsRemaining` −1, and the §14.10 `endless` object. Chunks come from `mulberry32(seed+1000)`, chunk 0 is `S`. Generation keeps `topRow <= player.y − 40`, and must hold after a teleport of 400 rows. Emit `chunk` events.
- **M14 (glitch), accepted 129/129.** Glitch moves north during `playing` ticks only, by `v/60` with `v = min(6, 2 + 0.25×floor(playTicks/600))`, tripled while `glitchY − player.y > 20`. It does not move in `ready` or `paused`. Contact kills with `cause:'glitch'`, `lives:0`, `dying`, then `gameOver` after 90 ticks, and invulnerability does not protect. Drones behind the glitch (`glitchY − drone.y < 0.5`) are removed with `droneLost`.
- **M15 (drones), accepted 136/136.** Drones spawn from `H`, `L`, `Z`, `F`, `W` markers in row-major order, ids from 1 per game and increasing. Sleepers start asleep and wake at Manhattan distance ≤ 6. Hunter speed 6.5. `spawnDrone(type,x,y,dir?)` is in the hook. Use `setDrone(id, …)` without column wrapping in endless.
- **M16 (views), accepted 142/142.** 2D: `viewTop = player.y − 20`, glitch area painted with deterministic integer-hash noise (no `Math.random`). 3D endless `top` camera target `(13, 30, pz − 6)`, fov 50. Five drone colours and wall tops (`#166534`) are checked by pixel. Classic colours are unchanged.
- **Determinism (§7.11, §14.9):** `highScore` and `bestDistance` persist in localStorage by design. Exclude them when comparing two runs with the same seed.
