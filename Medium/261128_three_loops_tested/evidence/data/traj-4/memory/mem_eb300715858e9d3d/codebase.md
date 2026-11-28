# SPARK RUN codebase (M13+)

Layout (plain HTML/CSS/JS, no build, no external URLs, no Math.random):
- index.html loads with `defer`, in order: js/endless.js, js/sim.js, js/audio.js, js/render.js, js/view3d.js, js/main.js.
- js/sim.js (~980 lines): pure simulation. Holds MAZE, state `s`, `tickOnce()`, `refreshDerived()`, `updateDrone`, `chooseDir` (drone turn rule, spec 7.5), `startOverload`, `checkCollisions`, `die(cause)`, `ensureChunks`, `endlessTick`, the public API (`reset`, `step`, `input`, `getState`, `setFlags`, `tileAt`), and a `debug` object near the end.
- js/main.js: test hook. It wraps every `sim.debug` key automatically, so a new debug method needs no main.js change.
- js/endless.js: `TEMPLATES` (S, A–F; 27 cols x 16 rows, row 0 first), mulberry32, chunk rule. Exported as `window.SparkEndless`.
- render.js and view3d.js read `s.tiles` and `s.drones`. Drone colour is keyed by `d.name` (render.js ~169). Unknown names draw without colour, so add an entry for any new drone type.

Endless mode (spec section 14):
- `reset({mode:'endless'})`: gameMode 'endless', lives 1, Spark at (13,-2) facing up, topRow -47, chunks ['S','A','B']. Chunk 0 is S; chunks j>=1 use mulberry32(seed+1000).
- Classic reset: gameMode 'classic', endless null.
- tileAt: row -47 generated, row -48 null, y>0 null. No tunnel wrap in endless.
- `endlessTick()` order (14.4): Spark, drones, collisions, overload, glitch. Keep it.
- Debug helpers (14.10): setGlitch(y), setChain(n) (no-ops in classic); setFlags({freezeGlitch}) stops the glitch but it still kills on contact; debug.clearDrones() (no-op in classic).
- debug.spawnDrone(type, x, y, dir?) returns the id. debug.setDrone(id, props) dispatches on id in endless mode. getState().drones has `id` in endless only. See drones.md.

Overload: endless ticksLeft is 360 (classic uses overloadDuration(level)); `flashing` when ticksLeft <= 120. Endless drones reuse the same overload code.

Glitch (M14, 14.2–14.3):
- State in `s.endless` (`glitchY: 6`, base speed 2, near sim.js:656). Moves in `endlessTick()`.
- Catch-up ×3 while glitchY − player.y > 20. `glitchSpeed` must report the effective value (base × mult) for that tick.
- `die('glitch')` sets `s.lives = 0` (~sim.js:533), ignoring `invulnerable`.
