# Spec details that are easy to misread

- SPEC.md is SDD v1.2. Section 14 is the endless mode OVERFLOW; milestones M13–M20 are in it.
  Milestone text is in section 11 (e.g. "### M14 — The glitch" near line 550, M13 near line 540).
  Section 13 is the 3D view (v1.1). Acceptance criteria are tagged AC-<milestone>.<n>, some with tags such as [hook-contract].
- Section 5.3: walkability. 7.4 targets. 7.5 drone decision rule: at tile centres, pick among walkable neighbours,
  excluding the reverse of the current dir. 7.7 collisions. 8.1 speeds (tiles/s). 8.2 mode schedule. 8.3 overload
  duration (endless uses 360 ticks). 8.4 release thresholds (bitsEaten).
- 14.1: the glitch starts at glitchY 6 with speed 2; it does not move in ready or paused phases.
- 14.2: speed steps with playTicks: 2 until playTicks 600 (then 2.25), 2.25 until 1200 (then 2.5). playTicks counts ticks already played.
- 14.4: rows south of the glitch front are discarded "for good" (not hidden). Drones the glitch reaches are lost (droneLost).
- 14.5: each chunk marker H, L, Z, F, W spawns an endless drone when the chunk is generated. Markers still become bits in tileAt.
- 14.8: pickup type colours (used by the M18 3D sprites).
- 14.9: bestDistance is persisted like the high score (load at startup, save on game over).
- 14.10: the full endless object defines the state keys listed in workflow.md.
- Chunk generation: chunk 0 is always 'S'; later chunks use the 6-letter template pick from mulberry32(seed + 1000).
  Templates are taken from SPEC.md at build time, not retyped.
- M15 drones as implemented (verifier 136/136). Re-check against SPEC section 15 before reuse:
  - Hunter: 6.5 tiles/s, targets Spark's tile, uses the 7.5 rule.
  - Faller: 4 tiles/s, down-first with side steps.
  - Sweeper: 5 tiles/s, reverses at walls.
  - Lancer: idle until Spark is on a clear row/column within 12 tiles, charges at 10 tiles/s, stops at a wall (speed 0).
  - Sleeper: wakes at Manhattan distance <= 6, sleeps again beyond 12.
  - Drones move at tile centres and never enter non-walkable tiles.
- M16 presentation as implemented (verifier 142/142). Re-check against the M16 text before reuse:
  - 2D: viewTop = player.y - 20. Everything south of glitchY is painted red.
  - 3D endless top camera target (13, 30, pz - 6), fov 50. Walls and bits come from live rows within 30 rows of the camera.
  - Drone colours: five types, sleeper drawn darker when asleep. The glitch is a #ef4444 quad.
  - In first-person mode the endless view draws no Spark sprite. HUD #hud-chain and #hud-distance show only in endless.
- M17 chain and overflow as implemented (verifier 147/147). Re-check against the M17 text before reuse:
  - Bit value depends on chain length band (10/20/30/40). Harness-checked: 64th bit in a chain = 10, 65th = 20.
  - New game: chain 0, bestChain 0, overflows 0.
  - Chain breaks when Spark enters an empty tile; the sim emits chainBroken with the chain length.
  - Overflow: destroys every endless drone for +100 each, increments overflows, resets chain to 0, emits overflow,
    and announces 'Overflow' (#announcer).
- M18 power-ups as implemented (verifier 154/154 on attempt 1). Re-check against SPEC 14.8 and the M18 text before reuse:
  - Each P tile in a generated chunk gets type loadout[(j + k) % 3], where k counts the P tiles in that chunk.
    Confirm what j is in the spec formula.
  - Default loadout laser, freeze, bomb. Invalid loadout falls back to the default. Custom loadouts are accepted (magnet, fire, stealth).
  - First pickup sets power = { type, ticksLeft: 360 }, emits powerup, and announces the capitalised name (e.g. 'Laser').
  - Pickup during an active power = bigBit: +60 ticks (cap 600), +50 score, chain +1.
  - getState().endless.pickups lists uncollected pickups on live rows in generation order.
  - Freeze scales drone speed; stealth changes drone targets and sighting; bomb, fire and stealth have contact rules.
- Projection (3D view): depth = d·forward; if depth < 0.05 there is no projection. Otherwise
  screenX = W/2 + f·xc/depth, screenY = H/2 − f·yc/depth, with f = (H/2)/tan(fov/2).
- Classic mode must keep its behaviour. Verify with a classic-start check and a classic-after-endless check (see pitfall 12).
