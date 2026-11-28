You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M17 — Chains and the overflow. Make every acceptance criterion of M17 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M17.

Acceptance criteria of M17 (from SPEC.md section 11):
- **AC-17.1** [scoring] `chain` counts bits; bit values are 10, 20, 30 and 40 by chain band, as in 14.6.
- **AC-17.2** [scoring] Entering an empty tile breaks the chain (`chainBroken` with its length); cores and pickups neither add to nor break it.
- **AC-17.3** [scoring] Reaching 256 triggers the overflow: every drone destroyed for +100 each, `overflows` +1, chain back to 0, event `overflow`.
- **AC-17.4** [scoring] `bestChain` keeps the longest chain of the game; a new game starts with `chain` and `bestChain` 0.
- **AC-17.5** [a11y] `#announcer` says `Overflow`, and `#hud-chain` follows `chain`.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_b99a139a3cbc4ac5f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `audio.js`, `render.js`, `view3d.js`, `main.js`. Endless HUD items: `#hud-chain`, `#hud-distance`. `[hidden]` hides them (CSS uses !important).
- `js/sim.js`: one IIFE closure, no DOM, no wall-clock time. Find code by name, not line number:
  - `MAZE`, `CHUNK_TEMPLATES` (after `var W = 27, H = 29;`); `PHASES`; `s.flags = {invulnerable, freezeDrones, freezeGlitch}`.
  - `isEndless()`, `endlessChar` (behind `endlessTileAt`), `ensureChunks()`, `die(cause)`, `emit`, `sfx`.
  - `tickOnce` dispatches by phase. `ready` lasts 120 ticks.
  - `var debug = {...}` (~line 1263): all test hooks. Endless-only hooks guard on `s.endless`.
  - Return tail exposes `debug`, `endlessTileAt`, `getState`, etc.
- Endless state (`s.endless`, from `reset({ mode: 'endless' })`): topRow -47, glitchY 6, glitchSpeed 2, playTicks 0, liveLimit 8, bottomRow 0, viewTop -22, 3 chunks, `chain`.
- Drones (M15): markers `H L Z F W` spawn in row-major order, ids from 1 per game. Hooks: `spawnDrone(type, x, y, dir?)` returns the id, `clearDrones`, `setDrone(id, …)`.
- `js/main.js`: builds `window.SparkRun` (~line 280). Wraps every `sim.debug` key as `SparkRun.debug.*`, so a new hook needs no main.js edit. Exposes `SparkRun.endless = {tileAt}` and passes `sim.endlessTileAt` to both renderers. Toggles endless HUD. Owns loop, input, overlay.
- `render.js` (2D) and `view3d.js` (3D): classic reads `s.tiles`. Endless reads walls and pickups through `tileAt`. The glitch overlay is drawn last (M16).
- `reset()` gives classic with `endless: null`. `reset({ mode: 'endless' })` gives lives 1, level 1, bitsRemaining -1.
- Coordinates are mode-aware: endless has no column wrap and no tunnel.
- Keep main.js edits to hook exposure and HUD wiring. Game logic goes in sim.js.

## pitfalls.md
# Pitfalls that failed the verifier or self-tests

- **Missing debug hook (M13, M15, M16).** A name the verifier calls but `sim.debug` lacks throws `S.debug.X is not a function`, failing the criterion. M13: `clearDrones`. M16 attempt 1 failed only on `setChain` (141/142). The M15 page check had already shown `setChain` and `givePower` as `undefined`, and nobody fixed them then.
- **Fix every hook a check reports as `undefined`, not only the one a criterion names.**
- **Grep the verdict's `debug.*` names before coding.** M13 attempt 2 found endless mode already present, needed only the missing hook, and passed 123/123.
- **Final hook check:** from a file:// load, confirm `typeof SparkRun.debug[name] === 'function'` for every hook the criteria use.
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
- **Spaces are rare (M16 harness).** About 1 in 1,260 generated tiles is a space. Pick any non-wall live tile as "open".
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
- **Speed checks:** measure over a window with no turns or walls (7.5 tiles/s classic).
- **Drone behaviour (§15, M15, verifier 136/136):** hunter speed 6.5, targets Spark's tile. Sleeper wakes at Manhattan distance ≤ 6 and sleeps beyond 12. Lancer is sighted on a clear row or column within 12 tiles, charges at 10 tiles/s, stops at a wall. Faller speed 4.
- **Endless 2D view (§16, AC-16.1/16.2):** `viewTop = player.y − 20`, also after Spark moves far north. Spark's centre pixel is Spark's colour. Every pixel south of the glitch front is red-dominant.
- **Chain and distance HUD (AC-16.6):** `#hud-chain` and `#hud-distance` are hidden in classic and visible in endless. Set the chain with `debug.setChain(n)`.

## workflow.md
# Workflow that worked

- **Start with the verdict.** Read the failures, then the relevant code. Fix only what the verdict names when the rest passes. M14 attempt 2 took 16 turns by changing one line. M16 attempt 2 took 7 turns (19 s) by adding one hook, after attempt 1 had rewritten render.js and view3d.js in full (35 turns, 336 s) and left 141/142.
- **Check for partial work first.** The workspace carries over. Grep e.g. `grep -n "glitch\|endless\|debug\|drone\|hud" js/sim.js js/main.js index.html`.
- **Fix the harness before the sim.** Most M14 attempt 1 failures were harness errors (glitch placed to kill at once, a one-tick-early expectation, a stale position). M15 had a hard-coded id, a short wait, and assertions ignoring new drones. M16 had off-canvas pixel samples and null `endless` reads in classic. Confirm phase, position, tick count and ids with `getState()` before blaming the sim.
- **Re-read after scripted edits.** A script rewrite changed sim.js on disk; re-read before editing code that depends on it.
- **Harness shape.** Node: load `js/sim.js` in a `vm` context with `window: {}`, then `window.SparkSim.create()`; drive with `step(n)`, `setPlayer`, `setGlitch`, `getState()`. Page: load `index.html` from file:// in headless Chromium and read `SparkRun.debug`. Keep scripts in the scratchpad.
- **Tool limits (M14–M16).** `sed -i`, heredocs with braces, multi-part bash (`;`, `head`, `$(...)`) and `cd` in compound commands needed approval or were refused. Use Edit for source, Write for scratch scripts, then run `node <file>` as one command.
- **Self-checks that caught real issues:** classic reset vs endless fields diff; file:// page load with no page errors and hooks exposed; random-input soak (M14 20000 ticks, M15 6000, M16 10 games with direct draw calls); determinism check; grep `Math.random` and `https?://` in js/; chunk templates verified by script; HUD text and visibility per mode.
- **Test classic after shared changes** (movement, tunnel wrap, bit counts, drones, renderers, HUD).
