# Drones (endless mode, M15; still in force for later milestones)

Sources: spec section 15 (AC-15.x), 14.5 (start states, dirs), 14.10 (hook fields), 7.5 (decision rule), 15.6 (overload).

- Spawning (AC-15.1): each drone marker in a chunk spawns one drone, row-major; ids start at 1 each game; `drones` ordered by `id`. Sleepers start asleep.
- Hunter: speed 6.5, targets Spark, follows the 7.5 rule (reuse the classic chooser).
- Sleeper: wakes at Manhattan distance <= 6; sleeps again beyond 12.
- Lancer: sighted along a clear row or column within 12 tiles, then charges; stops at walls.
- Faller: per 14.5. Core overload frightens active drones (15.6).
- Drones move and collide before the glitch step; the glitch removes any drone it reaches.
- Destroyed drones feed the M17 overflow count (100 each, once per drone).
- 2D colours (M16): five types; an asleep sleeper is `#475569`.
