# SPARK RUN codebase (browser game, plain JS, no build)

Paths are relative to the project root. Line numbers drift: grep for names.

- `js/sim.js`: pure simulation, no DOM, no wall clock. One IIFE, `'use strict'`. Holds TEMPLATES, `mulberry32`,
  `POWER_TYPES` / `DEFAULT_LOADOUT` (~61), `emit(type, details)`, `die(cause)`, `chaseTarget` (~414, classic),
  `computeTarget` (~432), `refreshDerived` (~439), `chooseDir` (~555), `reset(opts)` (~1040),
  `tickOnce` (~1115, `switch (s.phase)`), `getState`, `key(code)`, `debug` object (~1283).
  `ORDER` = up, left, down, right: the tie-break order for equal-distance drone choices.
- Endless block starts at `// ---- endless world (section 14) ----` (~700): `validLoadout` (~146), `eatBit`
  (~156), power-up code (~760-930), `ensureChunks`, `eChaseTarget` (~974), `eSight` (~1011),
  `endlessPlayingTick`, `endlessCollisions`.
- `js/main.js`: page shell, loop, input, HUD, title/game-over overlays, `window.SparkRun` hook (active with `?test=1`).
  - `SparkSim.create({onSfx, onPhase, onMute, onTick, onPowerup, ...})` (~56) wires sim hooks.
  - `announce(text)` (~30) writes `#announcer`. Called from `onPhase` and `onPowerup` (M18, capitalised type).
  - Every `sim.debug.*` key is forwarded automatically; a new debug helper needs no main.js edit.
  - `view3d` is NOT on the hook. Drive time with `SparkRun.step()`.
- `js/render.js` (2D), `js/view3d.js` (3D): endless reads `s.endless.rows` and `s.endless.pickups`.
  3D pickups: `addSprite(items, x, 0.3, y, ...)` with `PICKUP_COL[type]`.
- Events: to surface a sim event, add `hooks.onX(s)` next to `emit(...)` and pass it from main.js.
  `emit` pushes to `s.events` (capped at 50).
- HUD: `#hud-chain` and `#hud-distance` are VALUE elements; labels are sibling spans. `updateHud()` writes them.
- Phases: title, ready, playing, paused, dying, levelComplete, gameOver. `ready` lasts 120 ticks; tests
  that need `playing` should `reset` with `phase:'playing'`.
- Title screen (sim `key(code)`, `title` phase): `Enter` / `Space` start classic. `KeyE` (M19) calls
  `newEndlessGame()` (seed 1, default loadout, phase `ready`). Classic code was left untouched.

Endless mode:
- `reset({mode:'endless', seed, phase, loadout, score})` sets `gameMode:'endless'`, `lives:1`. Classic gives
  `gameMode:'classic'`, `endless:null`. Spark starts (13,-2) facing up, 7.5 tiles/s.
- Chunk 0 is template `S` with a wall at row -6, col 13. Later chunks use `mulberry32(seed + 1000)`; seed 1
  gives `ABABDFDFECAA`. Templates are 16 x 27.
- Glitch (M14): `glitchY` moves on `playing` ticks only; `die('glitch')` ignores `invulnerable`. Helpers:
  `freezeGlitch` flag, `debug.setGlitch`.
- Chains (M17, SPEC 14.6): chain increments BEFORE value `10 * (1 + floor((chain - 1) / 64))`. Overflow at 255.
  Helpers: `setChain`, `eatBits`, `setScore`, `setFlags`, `spawnDrone`, `setPlayer`.
- Drones (M15): `ensureChunks` spawns one per marker (`H` hunter, `L` lancer, `Z` sleeper, `F` faller,
  `W` sweeper). `spawnDrone` returns the id. Active drone collision calls `die('drone')`; asleep is harmless.
- Power-ups (M18, SPEC 14.7): loadout is 3 of `laser, freeze, bomb, stealth, fire, magnet`; invalid input falls
  back to `['laser','freeze','bomb']`. Pickup type = `loadout[(j + k) % 3]`. `getState().power` is
  `{type, ticksLeft}` only. `debug.givePower(type)` exists. `eSight` returns null under stealth.
- Best distance (M19): `bestDistance` is in the initial state (~282), separate from classic `highScore`.
  main.js loads it from localStorage key `sparkrun.bestDistance` at start-up, accepts only plain non-negative
  integers (`abc`, `-5`, `1.5x`, `NaN` are ignored), and saves on change and on endless game over.
- M19 overlays (main.js): title shows `OVERFLOW` with an `E` hint, plus `BEST DISTANCE n` when above 0.
  Endless game over shows `GAME OVER` and `DISTANCE n`; the announcer gets `Distance n`.
- Classic chase targets: hunter = Spark's tile; scout = Spark + 4 x dir; pincer = 2 x Spark - hunter tile.
- Endless drones have their own tick path; classic uses `updateDrone` guarded by `freezeDrones`.
- `refreshDerived` already calls `refreshEndlessDerived` in endless mode; do not call it again.
