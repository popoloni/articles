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
- Spark reaching the column-13 wall stops at (13,-5), so the glitch reaches Spark there in a long run (about 315 playing ticks in a run without input).
- Glitch rendering is planned for a later milestone (M16 per the session's reading of the spec).
