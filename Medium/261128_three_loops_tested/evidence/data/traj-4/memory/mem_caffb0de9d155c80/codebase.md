# SPARK RUN codebase (plain JS, no build step)

- `js/sim.js`: sim in one IIFE, no DOM. `W=27, H=29`, `NAMES` (~l.41), `EDRONE_SPEED` (~l.45), `CHAIN` (~l.58).
  `reset(opts)`, `chooseDir`, `updateSpark`, `chaseTarget`, `die()` (~l.765), `refreshDerived` (~l.335),
  `emit(type, details)` (`s.events` capped at 50), `sim.debug`. Title-phase key handling and `startEndless()` (M19) are here.
- Endless in sim.js (~l.390-500): `endOverload`, `generateChunks()` (types each `P` in row-major order),
  `endlessTile(x, y)` (row y is `rows[-y]`), `endlessEat`. Power-ups: `collectPower(type)` (~l.468), `powerEffects()`
  (~l.535), `powerCountdown()` (~l.553), `endPower`, `bombExplode`.
- `endlessTick` (~l.987 in the M19 run): updateSpark, endlessTileChange, endlessEat, drones (skipped when frozen),
  collisions, glitch; calls `powerEffects`, `powerCountdown`. `updateDistance` (~l.1034).
- `js/endless.js`: six 27x16 walled templates (S, A-F), `mulberry32`. Markers `H L Z F W` become drones; `P` is a
  pickup. Loaded first.
- `js/main.js` (page shell): builds `window.SparkRun` (reset, step, getState, debug, endless, view3d). `TEST_MODE` comes
  from `?test=1`. `debug` wraps every `sim.debug` key, so new hooks need no main.js edit. `announce(text)` (~l.60) is the
  only announcer. Title/overlay HTML is built here (~l.89-96). Best-distance persistence (`localStorage`
  `sparkrun.bestDistance`, M19) and the 3D camera setup are here too.
- `render.js` (2D) and `view3d.js` (3D) read `sim.s`, NOT the `getState()` snapshot. Anything they draw must be a field
  on `s.endless` set in `refreshDerived`. `render.js` `PICKUP` colours (~l.7): laser, freeze, bomb, stealth, fire, magnet.
- `index.html`: `#hud-chain`, `#hud-distance`, hidden unless endless (`[hidden]` in style.css overrides `.hud-item`).

Hooks:
- `onAnnounce` (M17) is routed to `announce()`. `setFlags` updates only the flags given, until `reset`.
- Classic `reset()`: `gameMode:'classic'`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- M15: `spawnDrone` returns the id (null outside endless); `setDrone` takes an id (endless) or name (classic).
  `clearDrones` acts in endless only. M16: `setChain(n)` sets `s.endless.chain = max(0, floor(n))`; M17 also raises
  the best chain. M18: `debug.givePower(type)` goes through `collectPower`, like a real pickup.
- M19: the title-phase `KeyE` handler calls `startEndless()` (seed 1, default loadout, phase `ready`). Enter/Space stay classic.
- Guard endless-only code with `gameMode === 'endless'`.

Endless state (`s.endless`): `glitchY, glitchSpeed, freezeGlitch, distance, bestDistance, chain, bestChain, overflows,
nextId, loadout, power, ptypes, fire`, plus M18 `pickups` and `beam` (set in `refreshDerived` for the renderers).
`s.drones` is ordered by id, row-major as chunks generate.
