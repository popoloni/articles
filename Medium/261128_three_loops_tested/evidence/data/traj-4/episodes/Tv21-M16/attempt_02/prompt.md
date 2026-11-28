You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M16 — Endless views. Make every acceptance criterion of M16 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M16.

Acceptance criteria of M16 (from SPEC.md section 11):
- **AC-16.1** [render] 2D: `viewTop = player.y − 20`; the pixel at Spark's centre is Spark's colour, also after Spark has moved far north (the view scrolls).
- **AC-16.2** [render] 2D: bits are drawn at their tiles and every pixel south of the glitch front is red-dominant.
- **AC-16.3** [camera] 3D: in the endless game the camera snaps after `reset` and glides by 13.4 towards the endless targets, including the endless `top` target; in `first` mode Spark is not drawn (classic and endless).
- **AC-16.4** [render] 3D: wall tops of the endless maze from above, and the five drone types in their colours (asleep sleeper darker).
- **AC-16.5** [render] 3D: the glitch quad is drawn in `#ef4444`.
- **AC-16.6** [dom] `#hud-chain` and `#hud-distance` show `chain` and `distance` during an endless game and are hidden in the classic game.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-16.6 [dom]: test crashed: page.evaluate: TypeError: S.debug.setChain is not a function

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_0895d5889f410bdcf (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `js/audio.js`, `js/render.js`, `js/view3d.js`, `js/main.js`.
- `js/sim.js`: one `(function () { 'use strict'; ... })()` closure. No DOM, no wall-clock time. Find code by function name, since line numbers drift:
  - `MAZE` (27x29 classic) and `CHUNK_TEMPLATES` S, A–F, placed after `var W = 27, H = 29;`.
  - `PHASES`: title, ready, playing, paused, dying, levelComplete, gameOver.
  - State `s.flags = { invulnerable, freezeDrones, freezeGlitch }`.
  - `isEndless()`, `tileXOf`/`tileYOf`, `endlessChar(x, y)` (behind `endlessTileAt`), `ensureChunks()`, `emit(type, details)`, `sfx(name)`.
  - `die(cause)`: lives -= 1, emits `death`, sets phase `dying`.
  - Endless drone code (M15): spawn, turning, sighting, movement, collisions, placed just before the endless tick. Glitch contact also destroys drones.
  - `endlessPlayingTick()`: endless tick in §14.4 order. Glitch movement, glitch contact kill, and drone steps are wired here.
  - `tickOnce`: dispatches by phase. `ready` counts 120 ticks, then `playing`.
  - `input(dir)`, `key(code)`: player input.
  - Tail: `return { s, reset, step, input, key, getState, debug, endlessTileAt, togglePause, toggleMute, MAZE, W, H }`, then `window.SparkSim = ...`.
- Endless state (`s.endless`, set by `reset({ mode: 'endless' })`): topRow -47, glitchY 6, glitchSpeed 2, playTicks 0, liveLimit 8, bottomRow 0, viewTop -22, 3 chunks.
- Endless drones (M15): markers `H L Z F W` in generated chunks spawn drones in row-major order with increasing ids, starting at 1 per game. `drones` is ordered by id, and each endless drone reports `id`. Hooks: `spawnDrone(type, x, y, dir?)` returns the new id, `clearDrones`, `setDrone(id, …)`.
- `js/main.js`: page shell. Builds `window.SparkRun` (around line 280) from `sim.create()`. It wraps every key of `sim.debug` as `SparkRun.debug.*`, so a new debug function needs no main.js edit (confirmed for `setGlitch` in M14 and the drone hooks in M15). It also exposes `SparkRun.endless = { tileAt: sim.endlessTileAt }`. Owns the real-time loop, input (KeyE on title starts endless), HUD, overlay. Hooks: `onPhase`, `onTick`.
- `js/render.js`, `js/view3d.js`: read the classic maze only. Endless tiles reach them only through sim accessors.
- `reset()` returns classic with `endless: null`. `reset({ mode: 'endless' })` sets gameMode 'endless', lives 1, level 1, bitsRemaining -1.
- Coordinate helpers are mode-aware: endless has no column wrap and no tunnel; classic keeps both.
- Keep `main.js` edits to one-line hook exposure. Put game logic in `sim.js`.

## pitfalls.md
# Pitfalls that failed the verifier or self-tests

- **Missing debug hook crashes criteria.** M13 attempt 1 passed 120/123; AC-13.4/13.5/13.6 crashed with `S.debug.clearDrones is not a function`. Add the function to `sim.debug`. main.js wraps every debug key, so a missing name becomes a crash, not a soft fail.
- **Grep the verifier's names before coding.** Search for each `debug.*` name in the verdict. M13 attempt 2 found endless mode already present, needed only the missing hook, and passed 123/123.
- **Check hook exposure after adding hooks.** In the M15 page check, `SparkRun.debug.setChain` and `givePower` were `undefined`. Confirm any name a criterion calls exists in `sim.debug`.
- **Reported speed must equal effective speed (M14, AC-14.2).** Attempt 1 scored 128/129: during catch-up (×3) it reported base 6, but the verifier expected 18. Fix: compute the catch-up multiplier before moving the glitch, then set `glitchSpeed = v × mult`. Passed 129/129.
- **Glitch kills on contact, even when invulnerable.** When `glitchY - player.y < 0.5` the sim calls `die('glitch')`. Calls such as `setGlitch(-100)`, `(-1)` or `(-500)` kill Spark on the same tick. Read Spark's position with `getState()` and place the glitch where the test needs it, or use `freezeGlitch`. In M15 a glitch 2 tiles behind Spark did not kill; the kill case passed only at -9.8 relative to Spark.
- **Discarded rows stay dead (M14).** Rows discarded by the glitch must not return when `setGlitch` moves the front backward.
- **Do not "fix" intended edges.** Spark stops at y = -5 in endless. A wall at (13, -6) is correct.
- **Endless tile bounds.** `tileAt` must return null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression after endless.** A classic reset must match a fresh page except `highScore`, a persistent maximum (7.11). Not a bug.
- **Moving Spark generates chunks and drones (M15).** `setPlayer` near the top can trigger chunk generation (while `topRow > player.y - 40`), which spawns new drones. Tests that assert "no drones" or fixed counts fail. Assert on specific ids (`!drones.some(d => d.id === hid)`).
- **Do not hard-code drone ids (M15).** Ids come from spawn order. After `clearDrones` the first id is not necessarily 1. Use the id returned by `spawnDrone` or read `getState().drones`.
- **Wait long enough for slow drones (M15).** A lancer needs about 100 ticks to reach a wall; a 60-tick wait failed. Compute waits from distance ÷ speed.

## spec_readings.md
# Spec details that were easy to misread

- **Chunk templates (SPEC §14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract them by script. Each block starts at a line `Template \`X\`:` and the fence is 3 lines later (not 2). An off-by-one gave a false "template mismatch" in M13 attempt 2. In M15 a script confirmed all seven match the spec.
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate after every tick while `topRow > player.y - 40`, and log a `chunk` event for each.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **Glitch speed (§14.2):** base `v = min(6, 2 + 0.25·floor(playTicks/600))`. The formula uses playTicks from before the tick, so the first 2.25 appears on tick 601, not 600. While `glitchY - player.y > 20`, the catch-up multiplier is 3. The reported `glitchSpeed` must include it.
- **Spec tension on glitchSpeed:** M14 attempt 2 read §14.4 as reporting base `v`. The verifier expected the effective speed (×3 during catch-up) and that passed. Follow the verifier.
- **Glitch activity:** the glitch moves only in `playing`, not in `ready` or `paused`.
- **Ready phase:** lasts 120 ticks before `playing`. Step through it before testing glitch or movement.
- **Glitch death:** a `death` event with `cause: 'glitch'` and lives 0. `dying` lasts 90 ticks, then `gameOver`.
- **`debug.setPlayer` returns nothing.** Read the position with `getState()` afterwards.
- **Speed checks:** measure over a window with no turns or walls (7.5 tiles/s for classic). A wrong window caused an M13 check to fail, not the sim.
- **Endless drone behaviour (M15, §15; verifier 136/136):** hunter speed 6.5, targeting Spark's tile. Sleeper wakes at Manhattan distance ≤ 6 and sleeps beyond 12. Lancer is sighted along a clear row or column within 12 tiles, charges at 10 tiles/s, and stops at a wall. Faller moves at speed 4.

## workflow.md
# Workflow that worked

- **Start with the verdict.** Read the verifier's failures, then the relevant code. M13 attempt 1 took 52 turns; attempt 2 took 25 by fixing only what the verdict named. M14 attempt 1 took 30 turns; attempt 2 took 16 by changing one line. M15 passed on attempt 1 in 39 turns (306 s) by writing its own harness covering each criterion.
- **Check for partial work.** The workspace carries over between attempts. Grep first, e.g. `grep -n "glitch\|endless\|debug\|drone" js/sim.js js/main.js`.
- **Fix the harness before the sim.** Most M14 attempt 1 failures were harness errors: a glitch placed where it killed Spark at once, an expectation one tick early, a stale position after 120 ticks of movement. M15 harness errors were a hard-coded id, a short wait, and assertions that ignored newly spawned drones. Confirm preconditions (phase, position, tick count, drone ids) with `getState()` before concluding the sim is wrong.
- **Re-read after scripted edits.** A script rewrite changed sim.js on disk, and the edit tool then warned the file had changed. Re-read before editing code that depends on it.
- **Node harness.** Load `js/sim.js` in a `vm` context with `window: {}` and use `window.SparkSim.create()`. Drive it with `step(n)`, `setPlayer`, `setGlitch`, `getState()`. Keep scripts in the scratchpad, not the game folders.
- **Shell and tool limits seen in M14 and M15.** `sed -i` and heredocs containing braces were refused or needed approval. `cd` in a compound command needed approval. Command substitution in an env assignment needed approval. Writes outside the working directory were refused. Use the Edit tool for source changes and the Write tool for scratch scripts, then run `node <file>` as one command. For scripted text edits, a `node -e` with fs read/replace/write worked. Do not add stray no-op commands.
- **Self-checks that caught real issues:** diff a classic reset against endless fields; load the page headlessly from file:// to confirm no page errors and that hooks are exposed; run a random-input soak (M15 used 6000 ticks; M14 used 20000) and a determinism check; grep `Math.random` and `http(s)://` in js/ (determinism and no-network rules); verify chunk templates against the spec by script.
- **Test classic too** after touching shared sim code (movement, tunnel wrap, bit counts, drones).
