# Endless drones (M15, spec 7.5 and 14.5; colours M16)

Spawning:
- Generating a chunk spawns one drone per marker H, L, Z, F or W, scanning row 0 first, left to right.
- Ids start at 1 per game and increase. Keep `drones` sorted by id.
- Start states and dirs follow the 14.5 table; a sleeper starts `asleep`.

Behaviour:
- Turns follow the 7.5 rule (`chooseDir`): walkable neighbours, excluding the reverse of the current dir.
- Hunter targets Spark through the same rule. Sleeper wakes by a Manhattan-distance rule (threshold in the spec's drone AI section).

Colours (M16):
- Endless names seen so far: hunter, lancer, sleeper, faller, sweeper. Each needs a colour entry in both render.js (2D) and view3d.js (3D).
- An asleep drone draws in #475569 (2D).

Hooks and tests:
- Address endless drones by id (setDrone(id, props)), not by name.
- To test a collision, put the drone on Spark's tile. A drone next to a pinned Spark walks away.

Classic path: drone names hunter, scout, pincer, drifter. Keep unchanged. Check that classic after endless equals a fresh classic reset.
