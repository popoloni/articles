# Milestone status and mechanics

## M13 (endless mode groundwork)
- Verifier: 120/123 on attempt 1 (missing `clearDrones` debug hook); fixed on attempt 2. See pitfalls.md #1.

## M14 (glitch, spec section 14, AC-14.1 to 14.6) — PASSED 129/129 on attempt 1, 23 turns
- Already implemented in `js/sim.js` before the attempt. No game files changed.
- AC-14.1: glitch starts at y=6 with speed 2; does not move in `ready` or `paused`; moves 2 tiles in 60 playing ticks.
- AC-14.2: speed is 2.25 after 600 playing ticks, capped at 6; the glitch moves ×3 while more than 20 tiles behind Spark.
- AC-14.3: contact gives a `death` event with `cause: 'glitch'`, `lives` 0, then `dying` for 90 ticks, then `gameOver`. Works with `invulnerable` on.
- AC-14.4: `tileAt` returns null for discarded rows; `bottomRow` = `min(0, floor(glitchY + 2))`.
- AC-14.5: `distance` never decreases during a game.
- AC-14.6: endless smoke runs end in `gameOver` with cause `glitch`; no exceptions.
- Spark reaching the column-13 wall stops at (13,-5), so the glitch reaches Spark there in a long run (about 315 playing ticks with no input).

## M15 (endless drones, spec section 14.5 onward, AC-15.1 to 15.5) — PASSED 136/136 on attempt 1, 33 turns, $0.157
- Changed `js/sim.js` only. Rendering not done (M16).
- AC-15.1: drone markers `H`/`L`/`Z`/`F`/`W` in generated chunks spawn hunter, lancer, sleeper, faller, sweeper drones; `spawnDrone` returns the id; `setDrone(id, ...)` works in endless.
- AC-15.2 to 15.5: hunter and awake sleeper at 6.5; sleepers wake at Manhattan distance <= 6 and sleep beyond 12; lancers sighted within 12 along a clear line and charge at 10 tiles/s; overload resets lancers.
- Early test failures were test geometry, not game bugs (pitfalls.md #3). No browser check was run.
- Glitch and drone rendering are planned for M16 (per the session's reading of the spec).
