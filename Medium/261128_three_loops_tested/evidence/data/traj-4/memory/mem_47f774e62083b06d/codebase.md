# SPARK RUN codebase (plain JS, no build step)

- `js/sim.js`: sim in one IIFE, no DOM. `W=27, H=29`.
  `reset(opts)`, `chooseDir`, `updateSpark`, `chaseTarget`, `die()` (~l.765), `refreshDerived` (~l.335),
  `emit` (`s.events` capped at 50), `updateHigh()` (~l.168, live `highScore`), `sim.debug`. Title keys and `startEndless()` (M19).
- Endless in sim.js (~l.390-500): `generateChunks()` (types each `P` row-major), `endlessTile(x, y)` (row y is `rows[-y]`;
  scrolled-off rows are null, so query live rows only), `endlessEat`, `collectPower` (~l.468), `powerEffects` (~l.535),
  `powerCountdown` (~l.553), `endPower`, `bombExplode`.
- Walkability: use `tileX`/`tileY` (integer tiles). `tileAt` with fractional `player.x/y` throws.
- `endlessTick` (~l.987): updateSpark, endlessTileChange, endlessEat, drones (skipped when frozen), collisions, glitch,
  powerEffects, powerCountdown. `updateDistance` (~l.1034).
- `js/endless.js`: six 27x16 walled templates (S, A-F), `mulberry32`. Markers `H L Z F W` become drones; `P` is a pickup.
- `js/main.js`: builds `window.SparkRun`. `debug` wraps every `sim.debug` key (no main.js edit for new hooks).
  `announce(text)` (~l.60) is the only announcer. Title HTML ~l.89-96. Best distance in `localStorage`
  `sparkrun.bestDistance` (M19). The rAF loop swallows render exceptions.
- `render.js` (2D) and `view3d.js` (3D) read `sim.s`, NOT `getState()`. Anything drawn must be a field on `s.endless`
  set in `refreshDerived`. `render.js` `PICKUP` colours (~l.7).
- `index.html`: `#hud-chain`, `#hud-distance`, hidden unless endless (`[hidden]` in style.css overrides `.hud-item`).

Hooks:
- Flags: `SparkRun.debug.setFlags` (not `SparkRun.setFlags`); updates only the flags given, until `reset`.
- Classic `reset()`: `gameMode:'classic'`, 4 drones. Endless: `reset({ mode: 'endless' })`. Guard endless code with `gameMode === 'endless'`.
- M15: `spawnDrone` returns the id (null outside endless); `setDrone` takes an id (endless) or name (classic); `clearDrones` endless only.
- M16: `setChain(n)` sets `s.endless.chain = max(0, floor(n))`; M17 also raises the best chain. M18: `debug.givePower(type)` goes through `collectPower`.
- M19: title `KeyE` calls `startEndless()` (seed 1, default loadout, phase `ready`). Enter/Space stay classic.

Endless state (`s.endless`): `chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain,
bestChain, overflows, nextId, loadout, power, ptypes, fire, viewTop`; M18 `pickups` and `beam` are set in `refreshDerived`.
`s.drones` is ordered by id, row-major as chunks generate.
