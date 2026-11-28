You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M15 — Endless drones. Make every acceptance criterion of M15 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M15.

Acceptance criteria of M15 (from SPEC.md section 11):
- **AC-15.1** [hook-contract] Drones spawn from the markers of generated chunks with increasing ids, their type, start `dir` and state; `drones` is ordered by `id`; `spawnDrone`, `clearDrones` and `setDrone(id, …)` work.
- **AC-15.2** [ai] Hunter: speed 6.5, target = Spark's tile, decision rule 7.5.
- **AC-15.3** [ai] Sleeper: asleep and harmless when far, wakes at Manhattan distance ≤ 6, sleeps again beyond 12.
- **AC-15.4** [ai] Lancer: idle until sighted along a clear row or column within 12 tiles, charges at 10 tiles/s in a straight line, stops at a wall; never sighted through walls.
- **AC-15.5** [ai] Faller (speed 4, prefers down, side rule) and sweeper (speed 5, horizontal, reverses at walls).
- **AC-15.6** [rules] Collisions: an active drone kills (`cause: 'drone'`), `invulnerable` protects, asleep drones are harmless; a core frightens active drones (speed 4), caught drones are destroyed and score 150, 300, 600, 1200.
- **AC-15.7** [glitch] Drones reached by the glitch are destroyed with `droneLost` events, and drones never move into discarded rows.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_3ad083f96d32cf43f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `js/audio.js`, `js/render.js`, `js/view3d.js`, `js/main.js`.
- `js/sim.js`: one `(function () { 'use strict'; ... })()` closure. No DOM, no wall-clock time. Find code by function name, since line numbers drift between attempts:
  - `MAZE` (27x29 classic) and `CHUNK_TEMPLATES` A–F plus S, placed after `var W = 27, H = 29;`.
  - `PHASES` array: title, ready, playing, paused, dying, levelComplete, gameOver.
  - State `s.flags = { invulnerable, freezeDrones, freezeGlitch }`.
  - `isEndless()`, `tileXOf`/`tileYOf`, `endlessChar(x, y)` (endless tile lookup behind `endlessTileAt`), `ensureChunks()`, `emit(type, details)`, `sfx(name)`.
  - `die(cause)`: lives -= 1, emits `death`, sets phase `dying`.
  - `endlessPlayingTick()`: endless tick in §14.4 order. Glitch movement and the glitch contact kill live here.
  - `tickOnce`: dispatches by phase. The `ready` phase counts 120 ticks, then moves to `playing`.
  - `input(dir)`, `key(code)`: player input.
  - Tail: `return { s, reset, step, input, key, getState, debug, endlessTileAt, togglePause, toggleMute, MAZE, W, H }`, then `window.SparkSim = ...`.
- Endless state (`s.endless`, set by `reset({ mode: 'endless' })`): topRow -47, glitchY 6, glitchSpeed 2, playTicks 0, liveLimit 8, bottomRow 0, viewTop -22, 3 chunks.
- Discard rule in `endlessChar`: `y > Math.min(e.liveLimit, e.glitchY + 2)` returns null. Also returns null for `y > 0`, `y < topRow`, and ungenerated rows.
- `js/main.js`: page shell. Builds `window.SparkRun` (around line 280) from `sim.create()`. It wraps every key of `sim.debug` as `SparkRun.debug.*` automatically, so a new debug function needs no main.js edit (confirmed for `setGlitch` in M14). It also exposes `SparkRun.endless = { tileAt: sim.endlessTileAt }`. Owns the real-time loop, input (KeyE on title starts endless), HUD, overlay. Hooks: `onPhase`, `onTick`.
- `js/render.js`, `js/view3d.js`: read the classic maze only. Endless tiles reach them only through sim accessors.
- `reset()` returns classic with `endless: null`. `reset({ mode: 'endless' })` sets gameMode 'endless', lives 1, level 1, bitsRemaining -1.
- Coordinate helpers are mode-aware: endless has no column wrap and no tunnel; classic keeps both.
- Keep `main.js` edits to one-line hook exposure. Put game logic in `sim.js`.

## pitfalls.md
# Pitfalls that failed the verifier

- **Missing debug hook crashes criteria.** M13 attempt 1 passed 120/123, but AC-13.4/13.5/13.6 crashed with `S.debug.clearDrones is not a function`. Fix: add the function to `sim.debug`. main.js wraps every debug key, so a verifier-called name missing from sim.debug becomes a crash, not a soft fail.
- **Grep the verifier's names before coding.** Search the workspace for each `debug.*` name the verdict mentions. M13 attempt 2 found endless mode already in place and needed only the missing hook; it passed 123/123.
- **Reported speed must equal the effective speed (M14, AC-14.2).** M14 attempt 1 scored 128/129. One tick after Spark was placed 30 rows north of the glitch (catch-up active), the verifier expected `endless.glitchSpeed` 18 (6 × 3), but the code reported base 6. Attempt 2 fixed it by computing the catch-up multiplier before moving the glitch and setting `glitchSpeed = v × mult`. It passed 129/129.
- **The glitch kills on contact, even when invulnerable (M14).** When `glitchY - player.y < 0.5` the sim calls `die('glitch')`. Harness calls such as `setGlitch(-100)`, `setGlitch(-1)` or `setGlitch(-500)` kill Spark on the same tick, so the intended state is never reached. Place the glitch just behind Spark (about -2, checked with `getState()`), or use `freezeGlitch`.
- **Discarded rows stay dead (M14).** Rows discarded by the glitch must not come back when `setGlitch` moves the front backward. M14 attempt 1 made this permanent.
- **Do not "fix" intended edges.** Spark stops at y = -5 in endless. A wall at (13, -6) is correct.
- **Endless tile bounds.** `tileAt` must return null for `y > 0`, x outside 0–26, and ungenerated rows.
- **Classic regression after endless.** A classic reset must match a fresh page except `highScore`, which is a persistent maximum (7.11). That is not a bug.

## spec_readings.md
# Spec details that were easy to misread

- **Chunk templates (SPEC §14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract them from the spec by script. Each block starts at a line `Template \`X\`:` and the fence is 3 lines later (not 2). An off-by-one here gave a false "template mismatch" in M13 attempt 2.
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate after every tick while `topRow > player.y - 40`, and log a `chunk` event for each.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **Glitch speed (§14.2):** base `v = min(6, 2 + 0.25·floor(playTicks/600))`. The formula uses playTicks from before the tick, so the first 2.25 appears on tick 601, not 600. While `glitchY - player.y > 20`, the catch-up multiplier is 3. The reported `glitchSpeed` must include it (see pitfalls).
- **Spec tension on glitchSpeed:** M14 attempt 2 read §14.4 as saying glitchSpeed reports base `v`. The verifier expected the effective speed (×3 during catch-up), and that passed. Follow the verifier's expectation.
- **Glitch activity:** the glitch moves only in `playing`, not in `ready` or `paused`.
- **Ready phase:** `ready` lasts 120 ticks before `playing`. Step through it before testing glitch or movement behaviour.
- **Glitch death:** gives a `death` event with `cause: 'glitch'` and lives 0. The `dying` phase lasts 90 ticks, then `gameOver`.
- **`debug.setPlayer` returns nothing.** Read the position with `getState()` afterwards.
- **Speed checks:** measure over a window with no turns or walls (7.5 tiles/s for classic). A wrong measurement window caused an M13 check to fail, not the sim.

## workflow.md
# Workflow that worked

- **Start with the verdict.** Read the verifier's failures, then the relevant code. M13 attempt 1 spent 52 turns; attempt 2 spent 25 by fixing only what the verdict named. M14 attempt 1 took 30 turns and attempt 2 took 16 by changing one line.
- **Check for partial work.** The workspace carries over between attempts. Grep first, e.g. `grep -n "glitch\|endless\|debug" js/sim.js js/main.js`.
- **Fix the harness before the sim.** Most M14 attempt 1 failures were harness errors: a glitch placed where it killed Spark at once, an expectation one tick early, and a stale position after 120 ticks of movement. Before concluding the sim is wrong, confirm the preconditions (phase, position, tick count) with `getState()`.
- **Re-read after scripted edits.** A script rewrite changed sim.js on disk, and the edit tool then warned the file had changed. Re-read before editing code that depends on it.
- **Node harness.** Load `js/sim.js` in a `vm` context with `window: {}` and use `window.SparkSim.create()`. Drive it with `step(n)`, `setPlayer`, `setGlitch` and `getState()`. Keep scripts in the scratchpad, not the game folders.
- **Shell and tool limits seen in M14.** `sed -i` and heredocs containing braces were refused or needed approval. `cd` outside the working directory was blocked. Command substitution inside an env assignment (`NODE_PATH=$(npm root -g)`) needed approval. Writes outside the working directory were refused. Use the Edit tool for source changes and the Write tool for scratch scripts, then run `node <file>` as one command. Do not add stray no-op commands.
- **Self-checks that caught real issues:** diff a classic reset against endless fields; load the page headlessly from file:// to confirm no page errors and that the hook is exposed; run a 20000-tick random-input soak; grep `Math.random` and `http(s)://` in js/ (determinism and no-network rules).
- **Test classic too** after touching shared sim code (movement, tunnel wrap, bit counts).
