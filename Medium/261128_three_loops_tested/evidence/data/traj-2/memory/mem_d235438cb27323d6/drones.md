# Drones (endless mode, M15)

Sources: spec section 15 (AC-15.x), 14.5 (start states and dirs), 14.10 (hook fields), 7.5 (decision rule), 15.6 (overload).

Spawning (AC-15.1):
- Each drone marker in a generated chunk spawns one drone, row-major order. Ids start at 1 each game.
- `drones` is ordered by `id`. Start states and `dir`s per 14.5. Sleepers start asleep.

Behaviour (verified by M15's checks):
- Hunter: speed 6.5, targets Spark, 7.5 rule.
- Sleeper: wakes at Manhattan distance <= 6; sleeps again beyond 12.
- Lancer: sighted along a clear row or column within 12 tiles, then charges; stops at walls.
- Faller: per 14.5.
- Core overload frightens active drones (15.6).
- Glitch destroys any drone it reaches. Drones move and collide before the glitch step.

Tests: freeze the glitch for drone-only checks, and derive expected numbers from the tick code first.
