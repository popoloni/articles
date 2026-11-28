You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M19 — Endless shell. Make every acceptance criterion of M19 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16, M17, M18) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M19.

Acceptance criteria of M19 (from SPEC.md section 11):
- **AC-19.1** [input] The title overlay shows `OVERFLOW`; `KeyE` starts an endless game from the title, `Enter` still starts the classic game.
- **AC-19.2** [dom] The endless game-over overlay shows `GAME OVER`, `DISTANCE n` and `SCORE n`; `Enter` returns to the title.
- **AC-19.3** [persistence] `bestDistance` is saved under `sparkrun.bestDistance`, restored after a reload, shown on the title as `BEST DISTANCE n`, and invalid stored values are ignored.
- **AC-19.4** [a11y] `#announcer` says `Distance n` when an endless game ends.
- **AC-19.5** [dom] Real-time endless play from `file://`, in 2D and 3D: `KeyE` starts, Spark goes north with the arrow keys, the glitch advances, no errors.
- **AC-19.6** [input] Pause freezes the endless game (glitch included); the d-pad and swipes steer Spark in the endless game.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_dda2ff9002b3c666f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `audio.js`, `render.js`, `view3d.js`, `main.js`. HUD items: `#hud-chain`, `#hud-distance` (endless only). `[hidden]` hides them (CSS uses !important).
- `js/sim.js`: one IIFE closure, no DOM, no wall-clock time. Find code by name, not line number:
  - `MAZE`, `CHUNK_TEMPLATES` (after `var W = 27, H = 29;`). Chunk templates carry `P` pickup tiles.
  - `DEFAULT_LOADOUT = ['laser','freeze','bomb']`, `POWER_TYPES` (laser, freeze, bomb, stealth, fire, magnet): near `ENDLESS_START`. Loadout validation lives here.
  - `PHASES`; `s.flags = {invulnerable, freezeDrones, freezeGlitch}`.
  - `isEndless()`, `endlessChar` (behind `endlessTileAt`), `ensureChunks()`, `die(cause)`, `emit`, `sfx`.
  - `emit(type, details)` pushes to `s.events` (capped at 50) and calls the optional `hooks.onEvent(type, ev)` passed to `create`. DOM side reacts through this; sim never touches the DOM.
  - Endless collecting (`endlessEat`, near the overload code): bit value, chain counter, `bestChain`, overflow at chain 256, `chainBroken` on entering a space.
  - Power-ups (M18): pickup collection, `power = {type, ticksLeft}`, `beam` (laser), fire-on-tile-change, bomb and stealth/burning collision in the collision step, power timers in `tickOnce`. Grep `power|pickup|beam|givePower` to find them.
  - `tickOnce` dispatches by phase. `ready` lasts 120 ticks.
  - `var debug = {...}` (~line 1263 and later): all test hooks. Endless-only hooks guard on `s.endless`.
  - Return tail exposes `debug`, `endlessTileAt`, `getState`, etc.
- Endless state (`s.endless`, from `reset({ mode: 'endless' })`): topRow -47, glitchY 6, glitchSpeed 2, playTicks 0, liveLimit 8, bottomRow 0, viewTop -22, 3 chunks, `chain`, `bestChain`.
- Drones (M15): markers `H L Z F W` spawn in row-major order, ids from 1 per game. Hooks: `spawnDrone(type, x, y, dir?)` returns the id, `clearDrones`, `setDrone(id, …)`.
- `js/main.js`: builds `window.SparkRun` (~line 290). Wraps every `sim.debug` key as `SparkRun.debug.*`, so a new hook needs no main.js edit. Exposes `SparkRun.endless = {tileAt}`, passes `sim.endlessTileAt` to both renderers, toggles endless HUD, owns loop, input, overlay and announcer (`announce(text)`).
  - Sim is created with `onEvent`. `overflow` calls `announce('Overflow')` (M17). Power events need the same wiring: the power-up announcement appears on screen as its name, e.g. `Magnet` (M18).
- `render.js` (2D) and `view3d.js` (3D): classic reads `s.tiles`. Endless reads walls and pickups through `tileAt`. The glitch overlay is drawn last (M16).
- `reset()` gives classic with `endless: null`. `reset({ mode: 'endless' })` gives lives 1, level 1, bitsRemaining -1.
- Coordinates are mode-aware: endless has no column wrap and no tunnel.
- Keep main.js edits to hook exposure, HUD and announcer wiring. Game logic goes in sim.js.

## pitfalls.md
# Pitfalls that failed the verifier or self-tests

- **Missing debug hooks (M13, M15, M16).** A name the verifier calls but `sim.debug` lacks throws `S.debug.X is not a function`. Grep the verdict's `debug.*` names before coding and fix every one reported `undefined`. Final check from file://: `typeof SparkRun.debug[name] === 'function'`.
- **`givePower` exists since M18.** `setFlags({freezeDrones:true})` freezes drones for power tests.
- **Report effective speed (M14, AC-14.2).** During catch-up (×3), `glitchSpeed` must be `v × mult`. Reporting base 6 scored 128/129.
- **Glitch kills on contact, even when invulnerable.** When `glitchY - player.y < 0.5`, `die('glitch')` fires. `setGlitch(-100)`, `(-1)` or `(-500)` kill Spark on the same tick. Place the glitch from `getState()` or use `freezeGlitch`.
- **Discarded rows stay dead (M14).** Rows the glitch passed must not return when `setGlitch` moves the front backward.
- **Intended edges are not bugs.** Spark stops at y = -5 in endless, so a wall at (13, -6) is correct.
- **Tile bounds.** `tileAt` returns null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression.** A classic reset must match a fresh page except `highScore`, a persistent maximum (7.11).
- **Drones (M15).** Moving Spark near the top spawns chunks and drones. Use the id returned by `spawnDrone` or read `getState().drones`; assert on specific ids, not counts. A lancer needs about 100 ticks to reach a wall, so compute waits as distance ÷ speed.
- **Pixel samples must project on-canvas (M16).** An off-canvas wall reads background.
- **Overflow needs its own announcer path (M17).** Check the on-screen text "Overflow", not only `bestChain`.
- **rAF swallows draw errors (M16).** Call the 2D and 3D draw functions directly in a soak.
- **Classic has `endless: null` (M16).** Guard reads of `st.endless.*`.
- **Test positions must be walkable (M18).** Check `tileAt` before placing Spark or a drone. Row -10, column 13 is a wall.
- **Check harness expectations against the sim (M18).** Two M18 failures were a wrong pause value and a wrong hunter direction map. Confirm with `getState()` first.

## spec_readings.md
# Spec details that were easy to misread

- **Chunk templates (§14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract by script. Each block starts at `Template \`X\`:` and the fence is 3 lines later, not 2 (an off-by-one caused a false mismatch in M13).
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate after each tick while `topRow > player.y - 40`, and log a `chunk` event for each. Pickups in chunks follow the loadout cycle (M18 harness: `loadout[(j+k)%3]`).
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **Glitch speed (§14.2):** `v = min(6, 2 + 0.25·floor(playTicks/600))`, using playTicks from before the tick (so 2.25 first appears on tick 601). While `glitchY - player.y > 20`, the multiplier is 3. Report `glitchSpeed` including it. The verifier expects effective speed.
- **Glitch activity:** moves only in `playing`, not in `ready` or `paused`. Death: `death` event with `cause: 'glitch'`, lives 0. `dying` lasts 90 ticks, then `gameOver`.
- **`debug.setPlayer` returns nothing.** Read position with `getState()`.
- **Speed checks:** Spark moves 0.125 tiles per tick (7.5 tiles/s classic). Measure over a window with no turns or walls. Tile changes happen at half-tile boundaries, so a tile-based check needs several extra ticks.
- **Drone behaviour (§15, M15, verifier 136/136):** hunter speed 6.5, targets Spark's tile. Sleeper wakes at Manhattan distance ≤ 6 and sleeps beyond 12. Lancer is sighted on a clear row or column within 12 tiles, charges at 10 tiles/s, stops at a wall. Faller speed 4.
- **Overflow and chain (§14, M17, verifier 147/147):** chain resets to 0 at 256 with an `overflow` event and the on-screen text `Overflow`. `bestChain` keeps the maximum.
- **Power-ups (§18, M18, verifier 154/154 on first attempt):** the first pickup sets `power = {type, ticksLeft: 360}` and emits `powerup`. Power timers only run on `playing` ticks. Pickup while a power is active is a big bit: +60 ticks capped at 600, +50 score, chain +1, `bigBit` event. Power ends with `powerEnd`. Laser `beam` runs up to 12 walkable tiles from Spark in its direction.
- **Endless 2D view (§16, AC-16.1/16.2):** `viewTop = player.y − 20`, also after Spark moves far north. Spark's centre pixel is Spark's colour. Every pixel south of the glitch front is red-dominant.
- **Chain and distance HUD (AC-16.6):** `#hud-chain` and `#hud-distance` are hidden in classic and visible in endless. Set the chain with `debug.setChain(n)`. `#hud-chain` follows `chain` and resets after overflow.

## workflow.md
# Workflow that worked

- **Start with the verdict.** Read the failures, then the relevant code. Fix only what the verdict names when the rest passes. M14 attempt 2 took 16 turns by changing one line. M17 passed 147/147 on attempt 1 with an `onEvent` hook in sim.js and an announcer call in main.js.
- **Full milestone on attempt 1 (M18, 36 turns, 154/154).** Groundwork (chunk `P` tiles, renderer pickup drawing) already existed. Grep for the missing logic, add it to sim.js, wire one announcer line in main.js, then test.
- **Check for partial work first.** Grep e.g. `grep -n "glitch\|endless\|debug\|drone\|hud\|chain\|power\|pickup" js/sim.js js/main.js index.html`.
- **Fix the harness before the sim.** Most failures were harness errors: glitch placed to kill at once, one-tick-early expectations, stale positions, hard-coded ids, short waits, off-canvas pixels, null `endless` reads, wrong bit or chain expectations, walls at test positions. Confirm phase, position, tick count and ids with `getState()` before blaming the sim.
- **Re-read after scripted edits.** A script rewrite changed sim.js on disk.
- **Harness shape.** Node: load `js/sim.js` in a `vm` context with `window: {}`, then `window.SparkSim.create()`; drive with `step(n)`, `setPlayer`, `setGlitch`, `getState()`. Page: load `index.html` from file:// in headless Chromium and read `SparkRun.debug`. Keep scripts in the scratchpad.
- **Tool limits.** `sed -i`, heredocs with braces and quotes, multi-part bash (`;`, `$(...)`, `cd` in compound commands) and `VAR=... && node -e` needed approval or were refused. Use Edit for source, Write for scratch scripts, Grep for search, then run `node <file>` as one command.
- **Self-checks that caught real issues:** classic reset vs endless field diff; file:// load with no page errors, hooks as functions, and on-screen announcer text (M18: `Magnet`); random-input soak (M14 20000 ticks, M17 14795 ticks with overflows, M18 all power types, 0 errors); determinism check; grep `Math.random` and `https?://` in js/; syntax check of each js file; chunk templates verified by script; HUD text and visibility per mode.
- **Re-test classic after shared changes** (movement, tunnel wrap, bit counts, drones, renderers, HUD).
