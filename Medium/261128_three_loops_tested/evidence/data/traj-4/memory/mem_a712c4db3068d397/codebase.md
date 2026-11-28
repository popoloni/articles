# SPARK RUN codebase (milestones M13+)

Layout (plain HTML/CSS/JS, no build, no external URLs, no Math.random):
- index.html loads, in order with `defer`: js/endless.js (M13), js/sim.js, js/audio.js, js/render.js, js/view3d.js, js/main.js. Keep new scripts before sim.js if sim.js needs them.
- js/sim.js: pure simulation (no DOM, no wall-clock). Holds MAZE, state `s`, `tickOnce()` (phase switch; endless games route to their own tick), `refreshDerived()`, `computeTarget`, `droneSpeed`, `updateDrone`, `checkCollisions`, `die(cause)`, the public API (`reset`, `step`, `input`, `key`, `getState`, `setFlags`, `toggleMute`, `tileAt`) and a `debug` object.
- js/main.js: page shell and test hook. It wraps every key of `sim.debug` automatically, so adding a method to `sim.debug` exposes it to the hook with no change to main.js. It also exposes `SparkRun.endless.tileAt`.
- js/endless.js (created in M13): `TEMPLATES` (S, A–F; 27 columns x 16 rows, row 0 first), the mulberry32 PRNG, and the chunk-generation rule. Exported as `window.SparkEndless`.
- js/render.js and js/view3d.js read `s.tiles` and `s.drones`. Both stay valid in endless mode, so they need no change.

Endless mode (spec section 14):
- `reset({mode:'endless'})`: gameMode 'endless', lives 1, level 1, bitsRemaining -1, Spark at (13,-2) facing up, topRow -47, chunks ['S','A','B'].
- Classic reset: gameMode 'classic', endless null.
- Chunk 0 is always S. Chunks j>=1 use mulberry32(seed+1000).
- tileAt: row -47 is generated, row -48 is null, y>0 is null.
- Endless movement has no tunnel wrap.
- Debug helpers from 14.10: setGlitch(y), setChain(n). Both are no-ops in classic mode. setFlags({freezeGlitch}) stops the glitch from moving but it still kills on contact.
- debug.clearDrones(): empties the drone list in endless mode, no-op in classic.
