You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M18 — Power-ups. Make every acceptance criterion of M18 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16, M17) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M18.

Acceptance criteria of M18 (from SPEC.md section 11):
- **AC-18.1** [power] Loadout default, custom and invalid; pickup types follow `loadout[(j + k) % 3]`; `pickups` lists them.
- **AC-18.2** [power] Collecting activates the power-up for 360 ticks (event `powerup`, announcement); the timer counts only `playing` ticks and ends with `powerEnd`; a further pickup is a big bit (+60 ticks up to 600, +50 score).
- **AC-18.3** [power] Laser: `beam` follows Spark's direction up to 12 tiles and stops at walls; drones in it are destroyed for 100 points.
- **AC-18.4** [power] Freeze quarters drone speeds; bomb turns a deadly contact into an explosion of radius 4 and also explodes when time runs out.
- **AC-18.5** [power] Stealth: no death on contact, hunters wander, lancers are not sighted. Fire: burning trail for 120 ticks destroys drones, contacts destroy drones.
- **AC-18.6** [power] Magnet eats the bits within Manhattan distance 3 every tick.
- **AC-18.7** [render] 3D: pickups are drawn at `(x, 0.3, y)` in their type colours.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_4b3e33eb83f42946f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `audio.js`, `render.js`, `view3d.js`, `main.js`. Endless HUD items: `#hud-chain`, `#hud-distance`. `[hidden]` hides them (CSS uses !important).
- `js/sim.js`: one IIFE closure, no DOM, no wall-clock time. Find code by name, not line number:
  - `MAZE`, `CHUNK_TEMPLATES` (after `var W = 27, H = 29;`); `PHASES`; `s.flags = {invulnerable, freezeDrones, freezeGlitch}`.
  - `isEndless()`, `endlessChar` (behind `endlessTileAt`), `ensureChunks()`, `die(cause)`, `emit`, `sfx`.
  - `emit(type, details)` pushes to `s.events` (capped at 50). It also calls the optional `hooks.onEvent(type, ev)` passed to `create` (M17), so the DOM side can react without sim touching the DOM.
  - Endless collecting (`endlessEat`, near the overload code): bit value formula, chain counter, `bestChain`, overflow at chain 256, `chainBroken` on entering a space. Power-ups and big/magnet bits are not built yet (later milestones).
  - `tickOnce` dispatches by phase. `ready` lasts 120 ticks.
  - `var debug = {...}` (~line 1263 and later): all test hooks. Endless-only hooks guard on `s.endless`.
  - Return tail exposes `debug`, `endlessTileAt`, `getState`, etc.
- Endless state (`s.endless`, from `reset({ mode: 'endless' })`): topRow -47, glitchY 6, glitchSpeed 2, playTicks 0, liveLimit 8, bottomRow 0, viewTop -22, 3 chunks, `chain`, `bestChain`.
- Drones (M15): markers `H L Z F W` spawn in row-major order, ids from 1 per game. Hooks: `spawnDrone(type, x, y, dir?)` returns the id, `clearDrones`, `setDrone(id, …)`.
- `js/main.js`: builds `window.SparkRun` (~line 290). Wraps every `sim.debug` key as `SparkRun.debug.*`, so a new hook needs no main.js edit. Exposes `SparkRun.endless = {tileAt}` and passes `sim.endlessTileAt` to both renderers. Toggles endless HUD. Owns loop, input, overlay, announcer (`announce(text)`).
  - Sim is created with `onEvent`; the `overflow` event calls `announce('Overflow')` (M17).
- `render.js` (2D) and `view3d.js` (3D): classic reads `s.tiles`. Endless reads walls and pickups through `tileAt`. The glitch overlay is drawn last (M16).
- `reset()` gives classic with `endless: null`. `reset({ mode: 'endless' })` gives lives 1, level 1, bitsRemaining -1.
- Coordinates are mode-aware: endless has no column wrap and no tunnel.
- Keep main.js edits to hook exposure, HUD and announcer wiring. Game logic goes in sim.js.

## pitfalls.md
# Pitfalls that failed the verifier or self-tests

- **Missing debug hook (M13, M15, M16).** A name the verifier calls but `sim.debug` lacks throws `S.debug.X is not a function`, failing the criterion. M13: `clearDrones`. M16 attempt 1 failed only on `setChain` (141/142).
- **`givePower` is still undefined (seen M15, M16, M17).** M17 left it missing because no M17 criterion called it. Power-ups are a later milestone, so add it when you build them, and check it early.
- **Fix every hook a check reports as `undefined`, not only the one a criterion names. Grep the verdict's `debug.*` names before coding** (M13 attempt 2 needed only one hook and passed 123/123). Final check from file://: `typeof SparkRun.debug[name] === 'function'`.
- **Report effective speed (M14, AC-14.2).** During catch-up (×3), `glitchSpeed` must be `v × mult`. Reporting base 6 scored 128/129.
- **Glitch kills on contact, even when invulnerable.** When `glitchY - player.y < 0.5`, `die('glitch')` fires. `setGlitch(-100)`, `(-1)` or `(-500)` kill Spark on the same tick. Place the glitch from `getState()` or use `freezeGlitch`.
- **Discarded rows stay dead (M14).** Rows the glitch passed must not return when `setGlitch` moves the front backward.
- **Intended edges are not bugs.** Spark stops at y = -5 in endless, so a wall at (13, -6) is correct.
- **Tile bounds.** `tileAt` returns null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression.** A classic reset must match a fresh page except `highScore`, a persistent maximum (7.11).
- **Moving Spark spawns drones (M15).** `setPlayer` near the top generates chunks and drones. Assert on specific ids (`!drones.some(d => d.id === hid)`), not on counts.
- **No hard-coded drone ids (M15).** Use the id returned by `spawnDrone`, or read `getState().drones`.
- **Wait for slow drones (M15).** A lancer needs about 100 ticks to reach a wall. Compute waits as distance ÷ speed.
- **Pixel samples must project on-canvas (M16 harness).** An off-canvas wall reads background.
- **Chain break counts the bit eaten on the way in (M17).** Eating the bit on the tile before the space raises the chain by one, so `chainBroken.length` is one more than a naive count. Expect `length` = chain before the space + 1.
- **Bit value uses the chain after incrementing (M17).** Chain 128 gives value 20 and chain 192 gives value 30. Harness expectations written against the pre-increment chain failed.
- **Overflow needs its own announcer path (M17).** The sim's overflow reset did not show "Overflow" on screen until main.js listened to the `overflow` event. Check the on-screen text, not only `bestChain`.
- **rAF swallows draw errors (M16).** Call the 2D and 3D draw functions directly in a soak to surface exceptions.
- **Classic has `endless: null` (M16 harness).** Guard reads of `st.endless.*`.

## spec_readings.md
# Spec details that were easy to misread

- **Chunk templates (§14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract by script. Each block starts at `Template \`X\`:` and the fence is 3 lines later, not 2 (an off-by-one caused a false mismatch in M13). M15's script confirmed all seven.
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate after each tick while `topRow > player.y - 40`, and log a `chunk` event for each.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **Glitch speed (§14.2):** `v = min(6, 2 + 0.25·floor(playTicks/600))`, using playTicks from before the tick (so 2.25 first appears on tick 601). While `glitchY - player.y > 20`, the multiplier is 3. Report `glitchSpeed` including it. M14 attempt 2 read §14.4 as base `v`, and the verifier expected the effective speed. Follow the verifier.
- **Glitch activity:** moves only in `playing`, not in `ready` or `paused`. Death: `death` event with `cause: 'glitch'`, lives 0. `dying` lasts 90 ticks, then `gameOver`.
- **`debug.setPlayer` returns nothing.** Read position with `getState()`.
- **Speed checks:** Spark moves 0.125 tiles per tick (7.5 tiles/s classic). Measure over a window with no turns or walls. Tile changes happen at half-tile boundaries, so a tile-based check needs several extra ticks.
- **Drone behaviour (§15, M15, verifier 136/136):** hunter speed 6.5, targets Spark's tile. Sleeper wakes at Manhattan distance ≤ 6 and sleeps beyond 12. Lancer is sighted on a clear row or column within 12 tiles, charges at 10 tiles/s, stops at a wall. Faller speed 4.
- **Overflow and chain (§14, M17, verifier 147/147):** chain resets to 0 at 256 with an `overflow` event and the on-screen text `Overflow`. `bestChain` keeps the maximum (256 in the test). Big bits and magnet bits are not implemented yet, so the 256 check applies only to the normal bit path so far.
- **Endless 2D view (§16, AC-16.1/16.2):** `viewTop = player.y − 20`, also after Spark moves far north. Spark's centre pixel is Spark's colour. Every pixel south of the glitch front is red-dominant.
- **Chain and distance HUD (AC-16.6):** `#hud-chain` and `#hud-distance` are hidden in classic and visible in endless. Set the chain with `debug.setChain(n)`. `#hud-chain` follows `chain` and resets after overflow.

## workflow.md
# Workflow that worked

- **Start with the verdict.** Read the failures, then the relevant code. Fix only what the verdict names when the rest passes. M14 attempt 2 took 16 turns by changing one line. M16 attempt 2 took 7 turns after attempt 1 rewrote render.js and view3d.js in full (35 turns, 336 s). M17 passed 147/147 on attempt 1 (24 turns) with a small change: an `onEvent` hook in sim.js and an announcer call in main.js.
- **Check for partial work first.** The workspace carries over. Grep e.g. `grep -n "glitch\|endless\|debug\|drone\|hud\|chain" js/sim.js js/main.js index.html`. In M17, most of the chain logic already existed; grep showed the missing pieces.
- **Fix the harness before the sim.** Most M14 attempt 1 failures were harness errors (glitch placed to kill at once, a one-tick-early expectation, a stale position). M15 had a hard-coded id, a short wait, and assertions ignoring new drones. M16 had off-canvas pixel samples and null `endless` reads in classic. M17's first harness had wrong expectations (bit band, chain at break, drone count). Confirm phase, position, tick count and ids with `getState()` before blaming the sim.
- **Re-read after scripted edits.** A script rewrite changed sim.js on disk; re-read before editing code that depends on it.
- **Harness shape.** Node: load `js/sim.js` in a `vm` context with `window: {}`, then `window.SparkSim.create()`; drive with `step(n)`, `setPlayer`, `setGlitch`, `getState()`. Page: load `index.html` from file:// in headless Chromium and read `SparkRun.debug`. Keep scripts in the scratchpad.
- **Tool limits (M14–M17).** `sed -i`, heredocs with braces, multi-part bash (`;`, `head`, `$(...)`), `cd` in compound commands, and `VAR=... && node -e "..."` were refused or needed approval. Use Edit for source, Write for scratch scripts, then run `node <file>` as one command.
- **Self-checks that caught real issues:** classic reset vs endless fields diff; file:// page load with no page errors and hooks exposed; random-input soak (M14 20000 ticks, M15 6000, M16 10 games with direct draw calls, M17 14795 ticks with overflows and chain breaks, 0 errors); determinism check; grep `Math.random` and `https?://` in js/; chunk templates verified by script; HUD text and visibility per mode; on-screen announcer text, not only sim state.
- **Test classic after shared changes** (movement, tunnel wrap, bit counts, drones, renderers, HUD).
