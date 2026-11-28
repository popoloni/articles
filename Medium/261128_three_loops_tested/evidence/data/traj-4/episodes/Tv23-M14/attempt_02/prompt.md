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

Memory store mem_a712c4db3068d397 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (milestones M13+)

Layout (plain HTML/CSS/JS, no build, no external URLs, no Math.random):
- index.html loads, in order with `defer`: js/endless.js (M13), js/sim.js, js/audio.js, js/render.js, js/view3d.js, js/main.js. Keep new scripts before sim.js if sim.js needs them.
- js/sim.js: pure simulation (no DOM, no wall-clock). Holds MAZE, state `s`, `tickOnce()` (phase switch; endless games route to their own tick), `refreshDerived()`, `computeTarget`, `droneSpeed`, `updateDrone`, `checkCollisions`, `die(cause)`, the public API (`reset`, `step`, `input`, `key`, `getState`, `setFlags`, `toggleMute`, `tileAt`) and a `debug` object.
- js/main.js: page shell and test hook. It wraps every key of `sim.debug` automatically, so adding a method to `sim.debug` exposes it to the hook with no change to main.js. It also exposes `SparkRun.endless.tileAt`.
- js/endless.js (created in M13): `TEMPLATES` (S, A–F; 27 columns x 16 rows, row 0 first), the mulberry32 PRNG, and the chunk-generation rule. Exported as `window.SparkEndless`.
- js/render.js and js/view3d.js read `s.tiles` and `s.drones`. Both stay valid in endless mode, so they need no change.

Endless mode (spec section 14):
- `reset({mode:'endless'})`: gameMode 'endless', lives 1, level 1, bitsRemaining -1, Spark at (13,-2) facing up, topRow -47, chunks ['S','A','B'].
- Classic reset: gameMode 'classic', endless null.
- Chunk 0 is always S. Chunks j>=1 use mulberry32(seed+1000).
- tileAt: row -47 is generated, row -48 is null, y>0 is null.
- Endless movement has no tunnel wrap.
- Debug helpers from 14.10: setGlitch(y), setChain(n). Both are no-ops in classic mode. setFlags({freezeGlitch}) stops the glitch from moving but it still kills on contact.
- debug.clearDrones(): empties the drone list in endless mode, no-op in classic.

## milestones.md
# Milestone status (from the sessions)

- M13 (endless world, spec section 14): done. Attempt 2 passed the verifier at 123/123. Attempt 1 passed 120/123, with failures caused by the missing `debug.clearDrones`.
- Carry forward for M14 and later: the endless game is now in place, so later milestones build on `endless.js` and the endless branch of `sim.js`. Keep the endless and classic paths separate, as in M13.
- The spec defines milestones M13–M20. Check which ones are implemented before editing, since the state of the code is what matters.

## pitfalls.md
# Pitfalls that failed the verifier or cost attempts

1. Missing debug hook methods (M13, attempt 1: 120/123). The verifier called `S.debug.clearDrones` and the test crashed with "is not a function" (AC-13.4, 13.5, 13.6). The executor had reported success. Fix: add `clearDrones` to `sim.debug` (attempt 2 then passed 123/123).
   Rule: before finishing, list every debug/hook name the spec's test-hook section mentions and confirm each one exists on `sim.debug` or the public API. Run a check that calls each one; do not rely on the code reading correctly.

2. Endless score leaking into classic high score (found in attempt 1). Raising the endless score also raised `highScore`, so a classic reset after endless play differed from a fresh page (breaks AC-13.7 and AC-20.4). Fix: guard `updateHigh` so endless scores never touch `highScore`. Track endless progress in `bestDistance`.
   Rule: after endless play, a classic reset must equal a fresh classic reset in every field. Diff the two states.

3. Template parser off by one. A parser started at the opening fence and captured it, so every template showed a DIFF. Fix: find the "Template `X`:" line, skip to the fence, step past it, then read rows until the closing fence. Verify all 27-character rows and 16 rows per template.

4. Wrong expectations in your own tests, not the game. Check the maze before asserting tile values (e.g. (1,0) is a bit `.`, not a wall). A wall at column 13, row -6 stops Spark at y=-5, so measure speed over a clear corridor. At 7.5 tiles/s, measure over 8 ticks to get exactly 1 tile.

## workflow.md
# Workflow that worked

Reading the spec:
- SPEC.md is large (about 73 KB). Do not `cat` it whole. Run `grep -n '^#'` for the headings, then `sed -n` only the sections the milestone needs (for M13: sections 3 and 14, plus the acceptance criteria for AC-13.x and AC-20.4).
- Acceptance criteria are tagged `AC-n.m [category]`. Map each one to the code it touches before editing.

Editing:
- Prefer targeted edits to sim.js. Keep the classic path unchanged and guard new logic with `gameMode === 'endless'`.
- Put new static data (templates, PRNG) in its own js file and load it from index.html.

Self-checks (these caught real problems):
- Node check that loads the real js files with a stub `window` (via `vm` or `eval`). Check template shape and the M13 state fields. Diff classic-after-endless against fresh classic.
- Stress run: 20,000 ticks in each mode, no exceptions, plus timing for `step(3600)` (about 9 ms).
- Headless browser check from file:// (Playwright loads from the global npm install). Confirm no console errors, the hook state, and endless behaviour after about 130 ticks.
- Static greps: no `https?://` outside the SVG namespace, no `Math.random`, no `eval`/`new Function`.

Tooling notes:
- Shell heredocs containing quotes and braces were rejected. Write scripts with the Write tool into the scratchpad directory, then run them with a simple `node <file>` command.
- Compound bash commands (several operations joined with `&&`, `;` or pipes) can trigger approval. Keep bash calls to one simple operation.
- Keep test scripts out of the project directory.
- Attempt 2 finished in 35 turns with about $0.04 of cost. Attempt 1 spent more time reading whole files and debugging the parser.
