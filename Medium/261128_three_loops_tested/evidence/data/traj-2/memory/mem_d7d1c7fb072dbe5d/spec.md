# Spec details (SDD v1.2, endless mode OVERFLOW)

- Find headings first (`grep -n "^## \|^### " SPEC.md`), then read the current milestone's AC lines in full. Do not edit SPEC.md; stay in the working directory.
- Milestones: M12 soak (~532), M16 Endless views (~569), M17 Chains (~578), M18 Power-ups (~586), M19 Endless shell (~596), M20 right after M19 (`grep -n "### M20"`). Section 14 (OVERFLOW) starts ~694. Criteria are `AC-N.x`.
- 7.5 is the drone decision rule (M15); an old note calls it "scroll speed". Confirm the heading first.
- 7.11 High score: `highScore` = max of stored and current score, updated live; stored under `sparkrun.highScore`.
- Endless start: `gameMode 'endless'`, `lives 1`, `bitsRemaining -1`, `glitchSpeed 2`, three chunks (first `S`), start tile (13, -2) facing up, ready.
- Chunks are 16 rows x 27 columns; chunk 0 is `S`, later ones use `mulberry32(seed + 1000)`. Generation runs after reset, each tick, and after `debug.setPlayer`.

Glitch (M14):
- Starts `glitchY` 6, speed 2; frozen in `ready` and `paused`. Advances north (`glitchY` decreases).
- `v = min(6, 2 + 0.25 * floor(playTicks / 600))`; per tick `v / 60`. Catch-up x3 while `glitchY - player.y > 20`. `glitchSpeed` reports `v` (18 at cap).
- Contact at `glitchY - player.y < 0.5` kills with cause `'glitch'`, ignoring `invulnerable`.

Views (M16): 2D `viewTop = player.y - 20`; pixels south of the glitch front are red-dominant; `#hud-chain` and `#hud-distance` show endless values and hide after classic reset.

Chains and overflow (M17): bit value 10/20/30/40 by chain band. Empty-tile entry breaks the chain (`chainBroken`); cores and pickups neither add nor break it. Each destroyed drone adds 100 once; `overflow` carries the `drones` count; announcer says "Overflow".

Power-ups (M18):
- AC-18.1: default loadout `laser, freeze, bomb`; duplicate or unknown loadouts rejected. Slot type `loadout[(j + k) % 3]`; `pickups` lists live uncollected ones.
- AC-18.2: first pickup gives a 360-playing-tick power (`powerup`); pickup during power is a big bit (+60 ticks, cap 600; +50 score; chain +1; `bigBit`). Expiry `powerEnd`.
- AC-18.3: laser runs up to 12 walkable tiles along Spark's direction; drones on it die (`zapped`, +100).

Endless shell (M19):
- AC-19.1: title shows `OVERFLOW`; `KeyE` starts endless (seed 1, default loadout, phase `ready`); `Enter` still starts classic.
- AC-19.2: game-over shows `GAME OVER`, `DISTANCE n`, `SCORE n`; `Enter` returns to title.
- AC-19.3: `BEST DISTANCE` hidden when none stored. `bestDistance` is game-wide, exposed on `endless`, persisted under `sparkrun.bestDistance`; only plain non-negative integers load.
- Input: d-pad and swipe both set `nextDir`.

Soak, determinism, budgets (M20, verified 165/165):
- AC-20.1 soak: 20,000 random-input ticks; Spark and drones on walkable live tiles, `topRow <= player.y - 40`, discarded rows `null`, score non-decreasing, no page or console errors.
- AC-20.2 determinism: two fresh pages, same seed and inputs, identical `getState()` and `getCamera()` each tick.
- AC-20.4 classic after endless matches a fresh page except `highScore`.
- AC-20.5 / AC-12.5 static: no `Math.random`, `eval`, `new Function`, external URLs.
- N1 no uncaught errors or `console.error`; N2 `step(3600)` < 1.5 s; AC-12.1 `render()` < 60 ms at 1000x1075.

Hook contract (M15, 14.10): `getState().endless` drones ordered by `id`, each with `id`; `spawnDrone(type, x, y, dir?)` returns the id; check field names against 14.10 before writing getters.
