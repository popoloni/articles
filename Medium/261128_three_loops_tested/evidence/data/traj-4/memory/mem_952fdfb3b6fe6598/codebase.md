# SPARK RUN codebase (M13+)

Layout (plain HTML/CSS/JS, no build, no external URLs, no Math.random, no eval/new Function):
- index.html loads with `defer`: js/endless.js, sim.js, audio.js, render.js, view3d.js, main.js. HUD ids `#hud-chain`, `#hud-distance` (endless only). Grep index.html before wiring a new id.
- Tiles: classic reads `s.tiles`; endless reads `s.endless.grid[-y][x]`.
- render.js (2D) and view3d.js (3D) read INTERNAL sim state `s`, not getState(). A getState-only field (e.g. `s.endless.pickups`) is not drawable; grep the stored field name.
- main.js: wraps every `sim.debug` key; HUD, announcer, `setCamera(m)`, `window.SparkRun.reset` (also calls `view3d.snap()`).
- endless.js: `TEMPLATES` (S, A–F; 27x16, row 0 first), mulberry32, chunk rule; `window.SparkEndless` (CHUNK_ROWS).
- Drone colours keyed by `d.name`; add an entry in both render.js and view3d.js.

Endless (spec 14):
- `reset({mode:'endless'})`: lives 1, Spark (13,-2) up, topRow -47, chunks ['S','A','B']; chunk j>=1 uses mulberry32(seed+1000). Classic reset sets endless null.
- tileAt routes to `endlessTileAt` when `isEndless()`; row -47 generated, row -48 null, y>0 null; no wrap.
- `endlessTick()` order (14.4): Spark, drones, collisions, overload, glitch. Keep it.
- Debug: setGlitch, setChain, clearDrones, setPlayer(tx,ty,dir) (calls ensureChunks), spawnDrone (returns id), setDrone(id, props). Glitch freeze: setFlags({freezeGlitch}).

Chain and overflow (M17): `endlessEat` holds chain bands (10/20/30/40) and break. `endlessOverflow()` runs after the bit that reaches 256: drones destroyed (+100 each), overflows++, chain 0, emits `overflow`, calls `onOverflow`. `debug.setChain` is a plain setter.

Power-ups (M18): see powerups.md.

Views: 2D endless viewTop = player.y − 20; 3D endless top (13, 30, pz − 6), fov 50. Camera snaps on reset and glides only on ticks.

Overload: endless ticksLeft 360; `flashing` at ticksLeft <= 120.

Glitch (M14): `s.endless.glitchY` (6), base speed 2, moves in `endlessTick()`; catch-up ×3 while glitchY − player.y > 20; `glitchSpeed` reports base × mult. `die('glitch')` ignores `invulnerable`.
