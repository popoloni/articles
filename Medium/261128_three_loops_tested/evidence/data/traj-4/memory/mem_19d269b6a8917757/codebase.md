# SPARK RUN codebase (plain JS, no build step)

- `js/sim.js`: sim in one IIFE, no DOM. `W=27, H=29`, `NAMES` (~l.41), `EDRONE_SPEED` (~l.45), `CHAIN` (~l.58).
  `reset(opts)`, `chooseDir`, `updateSpark`, `chaseTarget`, `die()`, `refreshDerived`, `emit(type, details)`
  (`s.events` capped at 50), `sim.debug`.
- Endless in sim.js (~l.390-500): `generateChunks()` (M18: types each `P` in row-major order), `endlessTile(x, y)`
  (row y is `rows[-y]`), `endlessEat` (bits, cores, pickups). Power-ups (M18): `livePickups`, `collectPower(type)`
  (~l.468), `powerEffects()` (~l.535), `powerCountdown()` (~l.553), `endPower`, `bombExplode`.
- `endlessTick` (~l.849-1010): updateSpark, endlessTileChange, endlessEat, drones (skipped when frozen), collisions,
  glitch; calls `powerEffects` and `powerCountdown` (~l.1000).
- `js/endless.js`: six 27x16 walled templates (S, A-F), `mulberry32`. Markers `H L Z F W` become drones; `P` is a
  pickup. Loaded first.
- `js/main.js`: builds `window.SparkRun` (reset, step, getState, debug, endless, view3d). `debug` wraps every `sim.debug`
  key, so new hooks need no main.js edit. `var s = sim.s` (~l.62). `announce(text)` (~l.60) is the only announcer.
- `render.js` (2D) and `view3d.js` (3D) read `sim.s`, NOT the `getState()` snapshot. Anything they draw must be a field
  on `s.endless` set in `refreshDerived`. `render.js` `PICKUP` colours (~l.7): laser, freeze, bomb, stealth, fire, magnet.
- `index.html`: `#hud-chain`, `#hud-distance`, hidden unless endless (`[hidden]` in style.css overrides `.hud-item`).
  Classic paths are unchanged; `drawDrone` falls back safely for unknown names.

Hooks:
- `onAnnounce` (M17) is passed by main.js and routed to `announce()`. `setFlags` updates only the flags given, until `reset`.
- Classic `reset()`: `gameMode:'classic'`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- M15: `spawnDrone` returns the id (null outside endless); `setDrone` takes an id (endless) or name (classic).
  `clearDrones` acts in endless only. M16: `setChain(n)` sets `s.endless.chain = max(0, floor(n))`; M17 also
  raises the best chain. M18: `debug.givePower(type)` goes through `collectPower`, like a real pickup.
- Guard endless-only code with `gameMode === 'endless'`.

Endless state (`s.endless`): `glitchY, glitchSpeed, freezeGlitch, distance, bestDistance, chain, bestChain, ptypes, fire`,
plus M18 `pickups` and `beam` (set in `refreshDerived` for the renderers). `s.drones` is ordered by id, row-major as
chunks generate.
