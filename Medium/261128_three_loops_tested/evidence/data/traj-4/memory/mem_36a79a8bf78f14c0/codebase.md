# SPARK RUN codebase (M13+)

Layout (plain HTML/CSS/JS, no build, no external URLs, no Math.random, no eval/new Function):
- index.html loads with `defer`, in order: js/endless.js, js/sim.js, js/audio.js, js/render.js, js/view3d.js, js/main.js.
- index.html holds the HUD. `#hud-chain` and `#hud-distance` were added in M16; main.js shows them in endless and hides them in classic.
- css/style.css: `[hidden]` and `hud-*` rules. Grep it, do not read it whole.
- js/sim.js (~1150 lines at M16 start; grep, then read in ranges): pure simulation. Holds MAZE, state `s`, `tickOnce()`, `refreshDerived()`, `updateDrone`, `chooseDir` (drone turn rule, spec 7.5), `startOverload`, `checkCollisions`, `die(cause)`, `ensureChunks`, `endlessTick`, the public API (`reset`, `step`, `input`, `getState`, `setFlags`, `tileAt`), and a `debug` object near the end.
- Tiles: classic reads `s.tiles` (set from MAZE in reset, ~sim.js:211). Endless tiles live in `s.endless.grid`, indexed by `-y`.
- js/main.js: test hook. It wraps every `sim.debug` key automatically, so a new debug method needs no main.js change. HUD text and show/hide also live here.
- js/endless.js: `TEMPLATES` (S, A–F; 27 cols x 16 rows, row 0 first), mulberry32, chunk rule. Exported as `window.SparkEndless`.
- js/render.js (2D, ~280 lines, rewritten in M16) and js/view3d.js (3D, ~217 lines) read sim state only. Drone colours are keyed by `d.name` in both. Unknown names draw without colour, so add an entry for each new drone name. Grep for `name` since line numbers moved in M16.

Endless mode (spec section 14):
- `reset({mode:'endless'})`: gameMode 'endless', lives 1, Spark at (13,-2) facing up, topRow -47, chunks ['S','A','B']. Chunk 0 is S; chunks j>=1 use mulberry32(seed+1000).
- Classic reset: gameMode 'classic', endless null.
- tileAt: row -47 generated, row -48 null, y>0 null. No tunnel wrap in endless.
- `endlessTick()` order (14.4): Spark, drones, collisions, overload, glitch. Keep it.
- Debug helpers (14.10): setGlitch(y), setChain(n) (no-ops in classic); setFlags({freezeGlitch}) stops the glitch but it still kills on contact; debug.clearDrones() (no-op in classic).
- debug.spawnDrone(type, x, y, dir?) returns the id. debug.setDrone(id, props) dispatches on id in endless mode. getState().drones has `id` in endless only. See drones.md.

Endless camera and views (M16):
- 2D: endless `viewTop = player.y − 20`; classic view is unchanged. Tiles are drawn at their world rows.
- 3D: endless `top` target is (13, 30, pz − 6), fov 50. The camera snaps on reset, then glides.
- Glitch: every pixel south of the glitch front is red-dominant in 2D. 3D has a red glitch quad.

Overload: endless ticksLeft is 360 (classic uses overloadDuration(level)); `flashing` when ticksLeft <= 120. Endless drones reuse the same overload code.

Glitch (M14, 14.2–14.3):
- State in `s.endless` (`glitchY: 6`, base speed 2, near sim.js:656). Moves in `endlessTick()`.
- Catch-up ×3 while glitchY − player.y > 20. `glitchSpeed` must report the effective value (base × mult) for that tick.
- `die('glitch')` sets `s.lives = 0` (~sim.js:533), ignoring `invulnerable`.
