You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M14 — The glitch. Make every acceptance criterion of M14 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M14.

Acceptance criteria of M14 (from SPEC.md section 11):
- **AC-14.1** [glitch] The glitch starts at 6 with speed 2, does not move in `ready` or `paused`, and moves 2 tiles in the first 60 `playing` ticks.
- **AC-14.2** [glitch] Speed schedule: 2.25 after 600 playing ticks, capped at 6; catch-up ×3 while `glitchY − player.y > 20`.
- **AC-14.3** [rules] The glitch kills Spark on contact (event `death` with `cause: 'glitch'`, `lives` 0, `dying` for 90 ticks, then `gameOver`), even when `invulnerable`.
- **AC-14.4** [generation] Rows more than 2 south of the glitch are discarded: `tileAt` returns `null`, `bottomRow` follows 14.2, and nothing can enter them.
- **AC-14.5** [rules] `distance` grows with northward progress, never decreases, and `bestDistance` follows it live.
- **AC-14.6** [glitch] `freezeGlitch` stops the glitch from moving but not from killing; `setGlitch` sets `glitchY`.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-14.2 [glitch]: `endless.glitchSpeed` one tick after Spark is placed 30 rows north of the glitch (catch-up: glitchY - player.y > 20): expected 18, got 6

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_ee34a38326384c8b (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase map (relative to game root)

- `index.html`: loads `css/style.css`, then `js/sim.js` (defer), `js/audio.js`, `js/render.js`, `js/view3d.js`, `js/main.js`.
- `js/sim.js` (~800+ lines): one `(function () { 'use strict'; ... })()` closure with no DOM and no wall-clock time. Holds MAZE (27x29 classic), the `CHUNK_TEMPLATES` A–F and S block (added after `var W = 27, H = 29;`), `reset(opts)`, `getState()`, `step(n)`, endless generation, scoring, overload, and the `debug` object.
- `js/main.js`: page shell. Builds `window.SparkRun` (around line 280) from `sim.create()`. It wraps every key of `sim.debug` as `SparkRun.debug.*`, and exposes `SparkRun.endless = { tileAt: sim.endlessTileAt }`. Also owns the real-time loop, input (KeyE on title starts endless), HUD and overlay. Hooks: `onPhase`, `onTick`.
- `js/render.js` and `js/view3d.js` read the classic maze. Endless tiles reach them only through the sim's accessors.
- `reset({ mode: 'endless' })` sets gameMode 'endless', lives 1, level 1, bitsRemaining -1, and the endless object. A plain `reset()` returns classic with `endless: null`.
- Coordinate helpers in sim.js are mode-aware: endless has no column wrap and no tunnel; classic keeps both.
- Keep `main.js` edits to one-line hook exposure. Put game logic in `sim.js`.

## pitfalls.md
# Pitfalls that failed the verifier

- **Missing debug hook crashes criteria.** M13 attempt 1 passed 120/123, but AC-13.4/13.5/13.6 crashed with `S.debug.clearDrones is not a function`. Fix: add the function to `sim.debug`. Since main.js wraps every debug key, a verifier-called name missing from sim.debug becomes a crash, not a soft fail.
- **Before coding, grep the verifier's names.** Search the workspace for each `debug.*` name the verdict mentions. Attempt 2 found the endless mode was already in place and only needed the missing hook, so it passed 123/123.
- **Re-check endless tiles for `y > 0` and `x` outside 0–26.** `tileAt` must return null there and for ungenerated rows.
- **Classic regression after endless.** A classic reset must match a fresh page except for `highScore`, which is a persistent maximum (7.11), so it is not a bug.
- **Spark stops at y = -5 in endless.** A wall at (13, -6) is correct, so do not "fix" it.

## spec_readings.md
# Spec details that were easy to misread

- **Chunk templates (SPEC §14.11):** 7 templates (S, A–F), each 16 rows of 27 chars. Extract them from the spec by script. Each block starts at a line `Template \`X\`:` and the fence is 3 lines later (not 2). An off-by-one here gave a false "template mismatch" in attempt 2.
- **Chunk order:** chunk 0 is `S`. Later chunks follow `mulberry32(seed + 1000)`. Generate after every tick while `topRow > player.y - 40`, and log a `chunk` event for each.
- **Endless init:** topRow -47, 3 chunks, bottomRow 0, glitchY 6, speed 2, viewTop -22, lives 1, bitsRemaining -1.
- **`debug.setPlayer` returns nothing.** Read position with `getState()` after calling it.
- **Speed checks:** measure over a window with no turns or walls (7.5 tiles/s for classic). Attempt 2's first 7.5 check failed only because the harness window was wrong.

## workflow.md
# Workflow that worked

- **Start with the verdict.** Read the verifier's failures, then the relevant code. Attempt 1 spent 52 turns; attempt 2 spent 25 by fixing only what the verdict named.
- **Check for partial work.** The workspace carries over between attempts, so check existing code (e.g. `grep -n "endless\|debug"`) before writing new code.
- **Re-read after scripted edits.** A script rewrite changed sim.js on disk, and the edit tool then warned that the file had changed. Re-read before the next edit that depends on surrounding code.
- **Harness in Node.** Load `js/sim.js` in a `vm` context with `window: {}` and read `window.SparkRun`/sim exports. Put test scripts in a scratch location, not in the game folders.
- **Shell limits.** Heredocs containing braces with quotes and compound `&&`/`||` chains were refused. Write scripts with the Write tool and run them as single commands.
- **Self-checks that caught real issues:** diff a classic reset against endless fields; a headless browser load from file:// to confirm no page errors; a 20000-tick random-input soak; grep for `Math.random` and `http(s)://` in js/ (determinism and no-network rules).
- **Test the classic game too** after touching shared sim code (movement, tunnel wrap, bit counts).
