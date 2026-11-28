# Drones (endless mode, M15; still in force)

Sources: AC-15.x, 14.5, 14.10, 7.5, 15.6.
- Spawning (AC-15.1): one drone per marker, row-major; ids start at 1 each game; `drones` ordered by `id`. Markers `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper. Sleepers start asleep.
- Hunter: speed 6.5, targets Spark via the 7.5 rule (reuse the classic chooser).
- Sleeper: wakes at Manhattan distance <= 6, sleeps beyond 12.
- Lancer: sighted along a clear row or column within 12 tiles, charges, stops at walls.
- Faller per 14.5. Core overload frightens active drones (15.6).
- Drones move and collide before the glitch step; the glitch removes any drone it reaches.
- 2D colours: five types; asleep sleeper `#475569`.

Power-up effects (M18): freeze lives in the speed table; stealth changes targeting and lancer sighting in shared code; laser kills drones on its beam; bomb and fire are collision rules. Test with drones unfrozen too.
