# SPARK RUN codebase (M13+)

Layout (plain HTML/CSS/JS, no build, no external URLs, no Math.random, no eval/new Function):
- index.html loads with `defer`: js/endless.js, js/sim.js, js/audio.js, js/render.js, js/view3d.js, js/main.js. HUD lives there; `#hud-chain`, `#hud-distance` (M16) shown in endless, hidden in classic.
- js/sim.js (~1150+ lines; grep, then read ranges): MAZE, state `s`, `tickOnce`, `refreshDerived`, `updateDrone`, `chooseDir` (7.5), `startOverload`, `checkCollisions`, `die(cause)`, `ensureChunks`, `createEndless`, `endlessEat`, `endlessTick`, `reset`, public API (`reset`, `step`, `input`, `getState`, `setFlags`, `tileAt`), `debug` object near the end. Raw state is `api.s`; there is no `api.endless`.
- Tiles: classic reads `s.tiles`; endless reads `s.endless.grid[-y][x]`.
- js/main.js: wraps every `sim.debug` key automatically (no change needed for new debug methods). HUD text, show/hide, announcer.
- js/endless.js: `TEMPLATES` (S, A–F; 27 cols x 16 rows, row 0 first), mulberry32, chunk rule; `window.SparkEndless`.
- js/render.js (2D), js/view3d.js (3D) read sim state only. Drone colours keyed by `d.name`; add an entry for each new name.

Endless (spec 14):
- `reset({mode:'endless'})`: lives 1, Spark (13,-2) facing up, topRow -47, chunks ['S','A','B']; chunk j>=1 uses mulberry32(seed+1000). Classic reset sets endless null.
- tileAt: row -47 generated, row -48 null, y>0 null. No tunnel wrap.
- `endlessTick()` order (14.4): Spark, drones, collisions, overload, glitch. Keep it.
- Debug (14.10): setGlitch(y), setChain(n), clearDrones (no-ops in classic); setFlags({freezeGlitch}) stops the glitch but it still kills on contact.
- debug.spawnDrone returns id; debug.setDrone(id, props). getState().drones has `id` in endless only.

Chain and overflow (M17, AC-17.x):
- Chain counting and break already existed in `endlessEat` (bands 10/20/30/40; 1st–64th bit = 10, 65th = 20). Chain state is in `s.endless`.
- `endlessOverflow()` runs right after the bit that brings chain to 256: destroys all drones (+100 each), `overflows++`, chain = 0, emits `overflow`, then calls the `onOverflow` hook; main.js announces "Overflow".
- getState exposes top-level `chain`, `bestChain`, `overflows` as well as `endless`.
- `debug.setChain(n)` is a plain setter and does not fire overflow.

Views (M16): 2D endless `viewTop = player.y − 20`; 3D endless `top` (13, 30, pz − 6), fov 50, camera snaps on reset then glides. Glitch: red-dominant pixels south of the front in 2D; red quad in 3D.

Overload: endless ticksLeft 360 (classic uses overloadDuration(level)); `flashing` at ticksLeft <= 120.

Glitch (M14): `s.endless.glitchY` (6), base speed 2, moves in `endlessTick()`. Catch-up ×3 while glitchY − player.y > 20; `glitchSpeed` reports base × mult. `die('glitch')` sets lives 0, ignoring `invulnerable`.
