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

Memory store mem_b9529cfda7c0c4f3 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build step)

## Layout and wiring
- `index.html` loads scripts in this order: `endless.js`, `sim.js`, `audio.js`, `render.js`, `view3d.js`, `main.js` (all `defer`). `endless.js` must load BEFORE `sim.js`.
- `js/sim.js` (~1000+ lines): pure simulation, no DOM, no wall-clock time. Contains MAZE, `mulberry32`, `speedTable`, `modeSchedule`, `overloadDuration`, `releaseThresholds`, `bonusFor`, `wrapX`, `reset`, `step`, `playingTick`, `die`, `tileAt`, and the `debug` object (setters such as `setGlitch` live on `debug`, not on state). Classic and endless share `reset`/`step`; endless state lives in `state.endless` (`gameMode: 'classic' | 'endless'`).
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11), chunk generator with `mulberry32` (spec 14.2), and a parser that turns drone markers into `.`.
- `js/main.js`: builds `window.SparkRun`. The `debug` object is made by wrapping every key of `sim.debug` (`Object.keys(sim.debug).forEach(...)`, ~line 279). `SparkRun.reset`/`SparkRun.step` wrap `sim.reset`/`sim.step`. `endless: sim.endless` is exposed (~line 297).
- `js/render.js` (2D) and `js/view3d.js` (3D) read the state. view3d's loop over `s.tiles[r]` must be guarded: endless has `tiles = []`.
- `js/audio.js`, `css/style.css`: no game logic.

## Spec anchors (SPEC.md)
- SPEC.md is ~73 KB; read it in offset/limit chunks, then only the section you need.
- Section 6: classic mode always keeps four drones.
- Section 11: acceptance criteria (AC-<milestone>.<n>, e.g. AC-14.3).
- Section 13.6: 3D automatic drawing (only while view is `3d`).
- Section 14: endless mode "OVERFLOW" (M13 onward). 14.2 generator, 14.11 templates. 14.1–14.6 cover the glitch (M14).

## Endless state facts (M13, verified)
- `reset({mode:'endless', seed, phase, loadout})`: gameMode 'endless', lives 1, level 1, bitsRemaining -1, Spark at (13,-2) facing up.
- A classic `reset()` gives gameMode 'classic' and `endless: null`.
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated rows, and discarded rows.
- Chunks are generated on reset and after each tick while `topRow > player.y - 40`; each emits a `chunk` event.
- Column 13 has a wall at row -6, so Spark turning up stops at (13,-5).

## Glitch facts (M14, verified in sim; see milestones.md)
- Glitch logic is already implemented in `sim.js` (state, tick, contact death, row discarding, `bottomRow`). Rendering of the glitch is not yet done (per the session's reading of the spec, M16).
</content>

## milestones.md
# Milestone status and mechanics

## M13 (endless mode groundwork)
- Verifier: 120/123 on attempt 1 (missing `clearDrones` debug hook); fixed on attempt 2. See pitfalls.md #1.

## M14 (glitch, spec section 14, AC-14.1 to 14.6) — PASSED 129/129 on attempt 1, 23 turns
- Already implemented in `js/sim.js` before the attempt. No game files changed.
- AC-14.1: glitch starts at y=6 with speed 2; does not move in `ready` or `paused`; moves 2 tiles in 60 playing ticks.
- AC-14.2: speed is 2.25 after 600 playing ticks, capped at 6; the glitch moves ×3 while more than 20 tiles behind Spark.
- AC-14.3: contact gives a `death` event with `cause: 'glitch'`, `lives` 0, then `dying` for 90 ticks, then `gameOver`. Works with `invulnerable` on.
- AC-14.4: `tileAt` returns null for discarded rows; `bottomRow` = `min(0, floor(glitchY + 2))`.
- AC-14.5: `distance` never decreases during a game.
- AC-14.6: endless smoke runs end in `gameOver` with cause `glitch`; no exceptions.
- Spark reaching the column-13 wall stops at (13,-5), so the glitch reaches Spark there in a long run (about 315 playing ticks in a run without input).
- Glitch rendering is planned for a later milestone (M16 per the session's reading of the spec).

## pitfalls.md
# Pitfalls that failed the verifier (and near-misses)

## 1. Debug hooks missing (M13 attempt 1: 120/123)
- Verifier crashed on `S.debug.clearDrones is not a function` (AC-13.4, 13.5, 13.6).
- Cause: `window.SparkRun.debug` is generated only from keys that exist on `sim.debug` (main.js wrap loop). The hook was never defined.
- Fix (attempt 2): add `clearDrones()` to `sim.debug`. In endless mode it empties `drones` and refreshes derived state, with no events and no score. In classic mode it is a no-op, because classic keeps its four drones (spec 6).
- Rule: every debug function a criterion calls must exist on `sim.debug` before the run. Grep the spec and the verifier's calls against `sim.debug` keys.

## 2. Self-checks that passed but missed the real surface
- M13 attempt 1 said "all checks pass" while the verifier still failed. Its checks never called the debug hooks the verifier uses.
- Check the public hook surface (`window.SparkRun.*`) against what the criteria call, not just the game behaviour.

## 3. Test-script geometry errors (not game bugs)
- Spark stops at the column-13 wall (row -5), so a 4-tick window never reaches bits at (13,-3). Use the real maze geometry and enough ticks.
- M14: a glitch set directly with `setGlitch` must be placed relative to Spark (glitch starts south, i.e. larger y, and moves toward decreasing y). A test that puts it in the wrong place kills Spark at once, which looks like a game bug but is not. Before reading a result, trace per tick (print tick, phase, glitchY, Spark y) to tell test error from game error.
- M14: when a long schedule test needs Spark alive, keep the glitch a set distance behind Spark each tick rather than setting one far-off value.
- Determinism checks across pages fail if `highScore` (persisted via localStorage) differs. Exclude `highScore` or use fresh browser state.

## 4. Renderer crash in endless mode
- view3d.js iterates `s.tiles[r][c]` for all rows. Endless has `tiles = []`, so this throws in 3D. Guard the loop when `gameMode === 'endless'`.
- Verify by rendering 3D during an endless game with random input and checking for page errors.

## 5. Glitch timing ambiguity (M14, passed first try)
- Glitch death goes `die` -> `dying` for 90 ticks -> `gameOver`. Test the full sequence, not only the `death` event.
- Glitch contact still kills with `invulnerable` on (M14 AC-14.3). Do not "fix" that to honour invulnerability.

## workflow.md
# Workflow for the next milestones (M13 took 3 attempts; M14 passed in 23 turns)

## Start of a milestone
1. Read the milestone's section of SPEC.md and its acceptance criteria (section 11) before editing. Do not rewrite code first (M13 attempt 1 did, at 38 turns; the 25-turn attempt read first).
2. Grep first for the names the milestone uses (e.g. `glitch`, `endless`, `gameMode`, `debug`). Groundwork may already exist: in M14 the sim already implemented the glitch, so no game file needed changes.
3. Check the hook wiring in `js/main.js` for every `debug` and `window.SparkRun` function the criteria use.

## Verifying a milestone
- Write a node harness that loads the real `js/endless.js` and `js/sim.js` (via `vm` with a stub `window`/`localStorage`), then check each criterion. This is faster than the browser for sim-only milestones.
- If a value is unexpected, trace it per tick before changing code. In M14 the trace showed the game was right and the test geometry was wrong.
- For rendering milestones, use the browser with page-error capture.

## Before declaring done
- Run `node --check` on every `js/*.js` file.
- Grep for `Math.random`, `eval(`, `new Function`, and `https?://` in index.html, css and js. The game must be deterministic and self-contained.
- Run a browser check per acceptance criterion, with page-error capture. Confirm zero errors.
- Smoke-test classic and a few random endless runs to confirm nothing throws (M14 did this).
- Check classic regressions when a change touches shared code (`reset`, `step`, `tileAt`).
- Check determinism with fresh browser state.
- Recheck the verifier's failure list against your criteria list. Any criterion that crashes must be fixed, not explained away.

## Tooling notes
- Compound shell commands (heredocs, `&&` chains with quoting, variables) were blocked for approval. Use the file Write/Edit tools for scripts, and keep Bash calls to single simple commands.
- Keep a single `node --check` call short; a compound loop with a variable was also blocked.
- Put scratch scripts in the session scratchpad, not in the project.
