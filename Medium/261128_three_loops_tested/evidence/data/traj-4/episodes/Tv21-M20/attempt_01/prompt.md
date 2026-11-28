You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M20 — Endless integration. Make every acceptance criterion of M20 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16, M17, M18, M19) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M20.

Acceptance criteria of M20 (from SPEC.md section 11):
- **AC-20.1** [quality] 20,000 ticks of an endless game with random input (invulnerable, power-ups collected along the way) keep the invariants: Spark and drones on walkable live tiles, `topRow ≤ player.y − 40`, discarded rows `null`, score never decreasing, no errors.
- **AC-20.2** [timing] Determinism of the endless game including power-ups, chains and the 3D camera.
- **AC-20.3** [quality] Endless `step(3600)` under 1.5 s; 3D `render()` in the endless game under 60 ms on average.
- **AC-20.4** [quality] A classic game after several endless games behaves exactly like a classic game in a fresh page (same states for the same seed and inputs).
- **AC-20.5** [quality] The static rules of AC-12.5 still hold.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_7a61db8be3750ef5 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `audio.js`, `render.js`, `view3d.js`, `main.js`. HUD: `#hud-chain`, `#hud-distance` (endless only). `[hidden]` hides them (CSS uses !important).
- `js/sim.js`: one IIFE closure, no DOM, no wall-clock time. Find code by name, not line number:
  - `MAZE`, `CHUNK_TEMPLATES` (after `var W = 27, H = 29;`). Chunk templates carry `P` pickup tiles.
  - `DEFAULT_LOADOUT`, `POWER_TYPES`: near `ENDLESS_START`. Loadout validation lives here.
  - `PHASES`; `s.flags = {invulnerable, freezeDrones, freezeGlitch}`.
  - `isEndless()`, `endlessTileAt` / `endlessChar`, `ensureChunks()`, `die(cause)`, `emit`, `sfx`.
  - `emit(type, details)` pushes to `s.events` (capped at 50) and calls `hooks.onEvent(type, ev)` from `create`. The sim never touches the DOM.
  - Endless distance: `updateProgress()`, called from `endlessPlayingTick`. Holds `distance` and `bestDistance` in `s.endless`.
  - Endless collecting (`endlessEat`): bit value, chain, `bestChain`, overflow at chain 256, `chainBroken`.
  - Power-ups (M18): grep `power|pickup|beam|givePower`.
  - `setStoredBestDistance(n)` (M19, exported): endless starts `bestDistance` from it. Non-integer, negative or non-numeric input becomes 0.
  - `tickOnce` dispatches by phase. `ready` lasts 120 ticks.
  - `var debug = {...}` (~line 1263 on): all test hooks. Endless-only hooks guard on `s.endless`.
- Endless state (`s.endless`, from `reset({ mode: 'endless' })`): topRow -47, glitchY 6, glitchSpeed 2, playTicks 0, liveLimit 8, bottomRow 0, viewTop -22, 3 chunks, `chain`, `bestChain`, `distance`, `bestDistance`.
- Drones (M15): markers `H L Z F W` spawn in row-major order, ids from 1 per game. Hooks: `spawnDrone` (returns the id), `clearDrones`, `setDrone`.
- `js/main.js`: builds `window.SparkRun` (~line 290). Wraps every `sim.debug` key as `SparkRun.debug.*`, so a new hook needs no main.js edit. Owns loop, input, HUD, overlay and announcer (`announce(text)`).
  - `SparkRun.key(...)` returns nothing. Read state with `getState()` after a key press.
  - Sim is created with `onEvent`. `overflow` calls `announce('Overflow')`. Power events announce their name (e.g. `Magnet`).
  - Storage (M19): `lsGet`/`lsSet` wrap localStorage. `sparkrun.bestDistance` is read at start-up and accepted only as a plain digit string.
  - Overlay (M19): the title, endless hint and best line are HTML. The cache compares rendered HTML, so text changes always repaint. Endless game over shows `GAME OVER`, `DISTANCE n`, `SCORE n`, saves the best and announces `Distance n`.
- `render.js` (2D) and `view3d.js` (3D): classic reads `s.tiles`. Endless reads walls and pickups through `tileAt`. The glitch overlay is drawn last.
- `reset()` gives classic with `endless: null`. `reset({ mode: 'endless' })` gives lives 1, level 1, bitsRemaining -1.
- Endless has no column wrap and no tunnel.
- Keep main.js edits to hook exposure, HUD, overlay and announcer wiring. Game logic goes in sim.js.

## pitfalls.md
# Pitfalls that failed the verifier or self-tests

- **Missing debug hooks (M13, M15, M16).** A name the verifier calls but `sim.debug` lacks throws `S.debug.X is not a function`. Grep the verdict's `debug.*` names first. Check from file://: `typeof SparkRun.debug[name] === 'function'`.
- **`givePower` exists since M18.** `setFlags({freezeDrones:true})` freezes drones for power tests.
- **Report effective speed (M14, AC-14.2).** During catch-up (×3), `glitchSpeed` must be `v × mult`. Reporting base 6 scored 128/129.
- **Glitch kills on contact, even when invulnerable.** When `glitchY - player.y < 0.5`, `die('glitch')` fires. `setGlitch(-100)` kills Spark on the same tick. Place the glitch from `getState()` or use `freezeGlitch`.
- **Discarded rows stay dead (M14).** Rows the glitch passed must not return when `setGlitch` moves the front backward.
- **Intended edges are not bugs.** Spark stops at y = -5 in endless, so a wall at (13, -6) is correct. In real-time tests, check "moved north" as distance ≥ 2 from the start (M19).
- **Tile bounds.** `tileAt` returns null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression.** A classic reset must match a fresh page except `highScore`, a persistent maximum (7.11).
- **Drones (M15).** Use the id returned by `spawnDrone` or read `getState().drones`; assert on specific ids, not counts. Compute waits as distance ÷ speed.
- **Pixel samples must project on-canvas (M16).** An off-canvas wall reads background.
- **Overflow needs its own announcer path (M17).** Check the on-screen text "Overflow", not only `bestChain`.
- **rAF swallows draw errors (M16).** Call the 2D and 3D draw functions directly in a soak.
- **Classic has `endless: null` (M16).** Guard reads of `st.endless.*`.
- **Walkable test positions (M18).** Check `tileAt` before placing Spark or a drone. Row -10, column 13 is a wall.
- **Check harness expectations against the sim (M18).** Confirm with `getState()` first.
- **Death tests (M19).** Step out of `ready` (120 ticks) before killing Spark. Classic starts with 3 lives, so use `lives: 1` for a one-kill test.
- **Overlay text regex (M19).** Digits run into letters (`3SCORE`), so `\b` fails. Use `(?!\d)`.
- **Browser closures (M19).** Pass Node variables into `page.evaluate` as arguments.

## spec_readings.md
# Spec details that were easy to misread

- **Chunk templates (§14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract by script. Each block starts at `Template \`X\`:` and the fence is 3 lines later, not 2 (an off-by-one caused a false mismatch in M13).
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate while `topRow > player.y - 40`, logging a `chunk` event each time. Pickups follow the loadout cycle `loadout[(j+k)%3]`.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **Glitch speed (§14.2):** `v = min(6, 2 + 0.25·floor(playTicks/600))`, with playTicks taken before the tick (2.25 first appears on tick 601). While `glitchY - player.y > 20`, the multiplier is 3. Report `glitchSpeed` including it.
- **Glitch activity:** moves only in `playing`. Death: `death` event with `cause: 'glitch'`, lives 0. `dying` lasts 90 ticks, then `gameOver`.
- **`debug.setPlayer` returns nothing.** Read position with `getState()`.
- **Speed checks:** Spark moves 0.125 tiles per tick (7.5 tiles/s classic). Tile changes happen at half-tile boundaries, so allow extra ticks.
- **Drones (§15, M15, verifier 136/136):** hunter speed 6.5, targets Spark's tile. Sleeper wakes at Manhattan distance ≤ 6, sleeps beyond 12. Lancer is sighted on a clear row or column within 12 tiles, charges at 10 tiles/s, stops at a wall. Faller speed 4.
- **Overflow and chain (§14, M17, verifier 147/147):** chain resets to 0 at 256 with an `overflow` event and the on-screen text `Overflow`. `bestChain` keeps the maximum.
- **Power-ups (§18, M18, verifier 154/154 on first attempt):** the first pickup sets `power = {type, ticksLeft: 360}` and emits `powerup`. Timers run only on `playing` ticks. A pickup during an active power is a big bit: +60 ticks capped at 600, +50 score, chain +1, `bigBit`. Power ends with `powerEnd`. Laser `beam` runs up to 12 walkable tiles.
- **Endless 2D view (§16, AC-16.1/16.2):** `viewTop = player.y − 20`, also after Spark moves far north. Every pixel south of the glitch front is red-dominant.
- **Chain and distance HUD (AC-16.6):** `#hud-chain` and `#hud-distance` are hidden in classic and visible in endless. Set the chain with `debug.setChain(n)`.
- **Endless shell (§14/§9.1, M19, verifier 160/160 on attempt 1):** the title lists `Press E for OVERFLOW (endless)`, while ENTER still starts classic. The best-distance line shows only when the stored best is above 0. Game over shows DISTANCE and SCORE, and the best is saved to `sparkrun.bestDistance`.

## workflow.md
# Workflow that worked

- **Start with the verdict.** Read the failures, then the relevant code. Fix only what the verdict names when the rest passes. M14 attempt 2 took 16 turns by changing one line.
- **Attempt-1 passes (M17 147/147, M18 154/154 in 36 turns, M19 160/160 in 43 turns).** Groundwork often already exists. Grep for the missing logic, put game logic in sim.js, and keep page text, storage and announcer wiring in main.js.
- **Check for partial work first.** Grep e.g. `grep -n "glitch\|endless\|debug\|drone\|hud\|chain\|power\|pickup" js/sim.js js/main.js index.html`. For endless shell work also grep `bestDistance|distance|OVERFLOW|announce`.
- **Fix the harness before the sim.** Most failures were harness errors: glitch placed to kill at once, one-tick-early expectations, stale positions, hard-coded ids, short waits, off-canvas pixels, null `endless` reads, walls at test positions, reading state right after `key()`, and regexes on joined text. Confirm phase, position, tick count and ids with `getState()` before blaming the sim. Every failing M19 check was a harness bug.
- **Re-read after scripted edits.** A string-replace patch to a test file left a stray fragment, so re-read the lines after bulk edits.
- **Harness shape.** Node: load `js/sim.js` in a `vm` context with `window: {}`, then `window.SparkSim.create()`. Page: load `index.html` from file:// in headless Chromium (Playwright) and read `SparkRun.debug`. Keep scripts in the scratchpad.
- **Tool limits.** Compound bash (`;`, `$(...)`, `cd` chains, `| grep -v ... ; echo`), `sed -i`, and heredocs with quotes needed approval or were refused. Use Edit for source, Write for scratch scripts, Grep for search, then run `node <file>` as one command.
- **Self-checks that caught real issues:** classic reset vs endless field diff; file:// load with no page errors, hooks as functions, on-screen announcer text (M18 `Magnet`, M19 `OVERFLOW`); random-input soak (M14 20000 ticks, M17 14795 ticks with overflows); determinism check; grep `Math.random` and `https?://` in js/; `node --check` on each js file; chunk templates verified by script.
- **Re-test classic after shared changes** (movement, bit counts, drones, renderers, HUD, overlay). M19 changed the shared overlay cache, and only the paths it touched were re-checked, so run earlier milestone suites too.
