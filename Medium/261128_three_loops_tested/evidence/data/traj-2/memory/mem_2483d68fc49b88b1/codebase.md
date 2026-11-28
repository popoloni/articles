# SPARK RUN codebase (browser game, plain JS, no build)

Paths are relative to the project root. Line numbers drift: grep for names.

- `js/sim.js`: pure simulation, no DOM, no wall clock. One IIFE, `'use strict'`. Holds TEMPLATES, `mulberry32`,
  `POWER_TYPES` / `DEFAULT_LOADOUT`, `emit`, `die(cause)`, classic `chaseTarget` (~414), `refreshDerived` (~439),
  `chooseDir` (~555), `reset(opts)` (~1040), `tickOnce` (~1115, `switch (s.phase)`), `tileAt` (~316),
  `getState` (~1401), `key(code)`, `debug` object (~1283). `ORDER` = up, left, down, right (drone tie-break).
- Endless block starts at `// ---- endless world (section 14) ----` (~700): `validLoadout`, `eatBit`, power-ups
  (~760-930), `ensureChunks`, `eChaseTarget` (~974), `eSight` (~1011), `endlessPlayingTick`, `endlessCollisions`.
- `js/main.js`: shell, loop, input, HUD, overlays, `window.SparkRun` hook (active with `?test=1`).
  `SparkSim.create({onSfx, onPhase, onPowerup, ...})` (~56) wires hooks; `announce(text)` (~30) writes `#announcer`.
  Every `sim.debug.*` key is forwarded automatically. `SparkRun.reset` wraps `sim.reset`, then calls `view3d.snap`,
  `redraw3d`, `updateHud`. `view3d` is NOT on the hook; drive time with `SparkRun.step()`.
- `js/render.js` (2D), `js/view3d.js` (3D): endless reads `s.endless.rows` and `s.endless.pickups`.
- Events: add `hooks.onX(s)` next to `emit(...)`, then pass it from main.js.
- HUD: `#hud-chain` and `#hud-distance` are VALUE elements; labels are sibling spans.
- Phases: title, ready, playing, paused, dying, levelComplete, gameOver. `ready` lasts 120 ticks; tests needing
  `playing` should `reset` with `phase:'playing'`.
- Title (`title` phase): `Enter`/`Space` start classic; `KeyE` calls `newEndlessGame()` (seed 1, phase `ready`).

Endless mode:
- `reset({mode:'endless', seed, phase, loadout, score})` sets `gameMode:'endless'`, `lives:1`. Classic has
  `endless:null`. Spark starts (13,-2) facing up, 7.5 tiles/s.
- `endlessTileAt`: null outside columns 0-26, for ungenerated rows, and south of the live band. Discarded rows are null.
- Chunk 0 is template `S` with a wall at row -6, col 13. Later chunks use `mulberry32(seed + 1000)`; seed 1
  gives `ABABDFDFECAA`. Templates are 16 x 27.
- Glitch: `glitchY` moves on `playing` ticks only; `die('glitch')` ignores `invulnerable`. Helpers: `freezeGlitch`, `setGlitch`.
- Chains (SPEC 14.6): chain increments BEFORE value `10 * (1 + floor((chain - 1) / 64))`. Overflow at 255.
  Helpers: `setChain`, `eatBits`, `setScore`, `setFlags`, `spawnDrone` (returns id), `setPlayer`.
- Drones: `ensureChunks` spawns one per marker (`H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper).
  Active drone collision calls `die('drone')`; asleep is harmless. Endless drones have their own tick path.
- Power-ups (SPEC 14.7): loadout is 3 of `laser, freeze, bomb, stealth, fire, magnet`; invalid input falls back to
  `['laser','freeze','bomb']`. Pickup type = `loadout[(j + k) % 3]`. `getState().power` is `{type, ticksLeft}`.
  `debug.givePower(type)` exists. `eSight` returns null under stealth.
- Best distance (M19): `bestDistance` in initial state, separate from classic `highScore`. main.js loads
  localStorage `sparkrun.bestDistance`, accepts only plain non-negative integers, saves on change and game over.
  Title shows `OVERFLOW` and `E` hint, plus `BEST DISTANCE n` above 0. Game over shows `GAME OVER`, `DISTANCE n`.
- Classic chase targets: hunter = Spark's tile; scout = Spark + 4 x dir; pincer = 2 x Spark - hunter tile.
- `refreshDerived` already calls `refreshEndlessDerived`; do not call it again.
- `getState()` exposes `phase`, `tick`, `gameMode`, `level`, `score`, `endless`. Use it for invariant checks.
