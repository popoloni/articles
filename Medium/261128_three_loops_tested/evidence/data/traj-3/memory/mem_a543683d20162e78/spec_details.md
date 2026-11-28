# Spec details that are easy to misread

SPEC.md layout (SDD v1.2): milestone text in section 11 (M13 ~line 540, M19 ~596, M20 ~605). Section 13 is 3D view.
Section 14 is endless OVERFLOW (M13–M20; 14.2 ~705; 14.7 power-ups ~763; 14.11 chunk templates ~817).
Criteria are tagged AC-<m>.<n>, some [hook-contract]. A milestone passes only with all earlier milestones' criteria.

7.5 drone rule: at tile centres pick among walkable neighbours, excluding the reverse of the current dir.

Endless rules:
- 14.1: glitch starts at glitchY 6, speed 2, does not move in ready or paused. It moves north (glitchY falls).
- 14.2: columns 0–26, rows y <= 0, 16-row chunks. Speed 2 until playTicks 600 (then 2.25), 2.25 until 1200 (then 2.5).
  playTicks counts ticks already played.
- Chunks: chunk 0 is 'S'; later chunks pick from the 6-letter template with mulberry32(seed + 1000).
  Expected: seed 1 -> SAB, 2 -> SCD, 7 -> SFB, 99 -> SDC, 12345 -> SEF.
- 14.4: rows south of the glitch are discarded for good. Drones it reaches are lost (droneLost).
- 14.5: markers H, L, Z, F, W spawn an endless drone when their chunk is generated; they still become bits.
- 14.7: loadout is three different powers from laser, freeze, bomb, stealth, fire, magnet; invalid -> default.
  The k-th P of chunk j (row-major) holds loadout[(j + k) % 3]. P is walkable.
- 14.9: bestDistance is saved like highScore (load at startup, save at game over).
- Classic must keep its behaviour: check classic-start and classic-after-endless against a fresh page.
- Soak criteria (M20, AC-20.1): no exceptions; Spark and drones on walkable live tiles; topRow <= player.y - 40;
  rows south of the glitch null; score never decreases. Check during the run, not only at the end.

As implemented (re-check against the milestone text before reuse):
- M15 drones: Hunter 6.5 t/s, targets Spark's tile. Faller 4 t/s. Sweeper 5 t/s, reverses at walls. Lancer idles until
  Spark is on a clear row or column within 12 tiles, then charges at 10 t/s. Sleeper wakes at Manhattan <= 6.
- M16 presentation: 2D viewTop = player.y - 20; rows south of glitchY are red.
- M17 chain/overflow: bit value by chain band 10/20/30/40 (64th = 10, 65th = 20). Chain breaks on an empty tile.
  Overflow destroys every endless drone for +100 each, resets chain, announces 'Overflow'.
- M18 power-ups: default loadout laser, freeze, bomb. First pickup sets power = {type, ticksLeft: 360}.
- M19 endless shell: Enter starts classic, KeyE endless. Title shows BEST DISTANCE n when > 0. Endless game over shows
  GAME OVER, DISTANCE n, SCORE n; Enter returns to title; #announcer shows 'Distance n'.

3D projection: no projection if depth = d·forward < 0.05; otherwise use the SPEC 13 formulas exactly.
