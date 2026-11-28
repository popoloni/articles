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

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_56efddd611ac4ee1 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build step)

## Layout and wiring
- `index.html` loads scripts in this order: `endless.js`, `sim.js`, `audio.js`, `render.js`, `view3d.js`, `main.js` (all `defer`). `endless.js` must load BEFORE `sim.js`.
- `js/sim.js` (~1000+ lines): pure simulation, no DOM, no wall-clock time. Contains MAZE, `mulberry32`, `speedTable`, `modeSchedule`, `overloadDuration`, `releaseThresholds`, `bonusFor`, `wrapX`, `reset`, `step`, `playingTick`, `die`, `tileAt`, and the `debug` object (setters such as `setGlitch`, `setDrone`, `clearDrones` live on `debug`, not on state). Classic and endless share `reset`/`step`; endless state lives in `state.endless` (`gameMode: 'classic' | 'endless'`).
- Approx. `sim.js` lines (M15): `createSim` ~124, `removeCollectible` ~332, `newWorld` ~584, `endlessState()` ~868.
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11), chunk generator with `mulberry32` (spec 14.2), and a parser that turns drone markers into `.`. Drone markers in a chunk are `H` (hunter), `L` (lancer), `Z` (sleeper), `F` (faller), `W` (sweeper).
- `js/main.js`: builds `window.SparkRun`. The `debug` object is made by wrapping every key of `sim.debug` (`Object.keys(sim.debug).forEach(...)`, ~line 279). `SparkRun.reset`/`SparkRun.step` wrap `sim.reset`/`sim.step`. `endless: sim.endless` is exposed (~line 297).
- `js/render.js` (2D) and `js/view3d.js` (3D) read the state. view3d's loop over `s.tiles[r]` must be guarded: endless has `tiles = []`. 2D `drawDrone` (~l.162) looks up colour by `d.name`; unknown names do not throw (view3d falls back to a default colour).
- `js/audio.js`, `css/style.css`: no game logic.

## Spec anchors (SPEC.md)
- SPEC.md is ~73 KB; read it in offset/limit chunks, then only the section you need (M15 read ~l.700-830).
- Section 6: classic mode always keeps four drones.
- Section 11: acceptance criteria (AC-<milestone>.<n>, e.g. AC-14.3).
- Section 13.6: 3D automatic drawing (only while view is `3d`).
- Section 14: endless mode "OVERFLOW" (M13 onward). 14.1–14.6 glitch (M14). 14.2 generator, 14.5+ drone rules (M15), 14.7 loadout, 14.11 templates.

## Endless state facts (M13, verified)
- `reset({mode:'endless', seed, phase, loadout})`: gameMode 'endless', lives 1, level 1, bitsRemaining -1, Spark at (13,-2) facing up. Any other or missing `mode` gives classic.
- A classic `reset()` gives gameMode 'classic' and `endless: null`.
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated rows, and discarded rows.
- Chunks are generated on reset and after each tick while `topRow > player.y - 40`; each emits a `chunk` event.
- Column 13 has a wall at row -6, so Spark turning up stops at (13,-5).

## Drone facts (M15, verified)
- Each drone marker in a generated chunk spawns one drone centred on it, in row-major order, ids from 1. `spawnDrone` returns the id; `setDrone(id, ...)` works in endless mode; `clearDrones` exists (see pitfalls.md #1).
- Types: hunter, lancer, sleeper, faller, sweeper. Hunter and awake sleeper move at 6.5 and steer toward Spark's tile (spec steering rule, which the session calls the "7.5 rule").
- Sleepers wake at Manhattan distance <= 6 and sleep again beyond 12. Lancers are sighted along a clear row or column within 12 tiles and charge at 10 tiles/s; overload resets lancers.
- Drone rendering was deferred to M16 (2D and 3D only need to tolerate the new names).

## Glitch facts (M14, verified in sim; see milestones.md)
- Glitch logic is in `sim.js` (state, tick, contact death, row discarding, `bottomRow`). Glitch rendering is not yet done (M16 per the session's reading of the spec).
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
- Spark reaching the column-13 wall stops at (13,-5), so the glitch reaches Spark there in a long run (about 315 playing ticks with no input).

## M15 (endless drones, spec section 14.5 onward, AC-15.1 to 15.5) — PASSED 136/136 on attempt 1, 33 turns, $0.157
- Changed `js/sim.js` only. Rendering not done (M16).
- AC-15.1: drone markers `H`/`L`/`Z`/`F`/`W` in generated chunks spawn hunter, lancer, sleeper, faller, sweeper drones; `spawnDrone` returns the id; `setDrone(id, ...)` works in endless.
- AC-15.2 to 15.5: hunter and awake sleeper at 6.5; sleepers wake at Manhattan distance <= 6 and sleep beyond 12; lancers sighted within 12 along a clear line and charge at 10 tiles/s; overload resets lancers.
- Early test failures were test geometry, not game bugs (pitfalls.md #3). No browser check was run.
- Glitch and drone rendering are planned for M16 (per the session's reading of the spec).

## pitfalls.md
# Pitfalls that failed the verifier (and near-misses)

## 1. Debug hooks missing (M13 attempt 1: 120/123)
- Verifier crashed on `S.debug.clearDrones is not a function` (AC-13.4, 13.5, 13.6).
- Cause: `window.SparkRun.debug` is generated only from keys that exist on `sim.debug` (main.js wrap loop). The hook was never defined.
- Fix: `clearDrones()` on `sim.debug`. Endless: empties `drones`, refreshes derived state, no events, no score. Classic: no-op (classic keeps four drones, spec 6).
- Rule: every debug function a criterion calls must exist on `sim.debug` before the run. Grep the spec and the verifier's calls against `sim.debug` keys.

## 2. Self-checks that passed but missed the real surface
- M13 attempt 1 said "all checks pass" while the verifier still failed; its checks never called the debug hooks the verifier uses.
- Check the public hook surface (`window.SparkRun.*`) against the criteria's calls, not only game behaviour.

## 3. Test-setup geometry errors (not game bugs) — the most common wasted turns
- M13: Spark stops at the column-13 wall (row -5), so a 4-tick window never reached bits at (13,-3). Use real maze geometry and enough ticks.
- M14: a glitch set with `setGlitch` must start relative to Spark (south, i.e. larger y, moving toward decreasing y). Placed wrongly, it kills Spark at once.
- M14: for a long schedule test that needs Spark alive, keep the glitch a set distance behind Spark each tick rather than one far-off value.
- M15: a sleeper placed on Spark's own tile woke immediately; a lancer 24 tiles away was outside its 12-tile sight range. Place test drones outside the trigger radius unless the test is about that trigger.
- Before reading any surprising result, trace per tick (tick, phase, Spark x/y, the actor under test) to separate test error from game error.

## 4. Renderer crash in endless mode
- view3d.js iterates `s.tiles[r][c]` for all rows. Endless has `tiles = []`, so this throws in 3D. Guard the loop when `gameMode === 'endless'`.
- Verify by rendering 3D during an endless game with random input and checking for page errors.

## 5. Glitch timing (M14, passed first try)
- Glitch death goes `die` -> `dying` for 90 ticks -> `gameOver`. Test the full sequence, not only the `death` event.
- Glitch contact still kills with `invulnerable` on (M14 AC-14.3). Do not "fix" that to honour invulnerability.

## 6. Unverified surfaces (M15)
- M15 passed 136/136 without a browser check; its node harness and soak (random input, six seeds, zero bad drone positions, zero exceptions) covered the sim only. Any change that touches rendering or the `SparkRun` hooks still needs a browser check with page-error capture.

## workflow.md
# Workflow for the next milestones (M13: 3 attempts; M14: 23 turns, first try; M15: 33 turns, first try)

## Start of a milestone
1. Read the milestone's section of SPEC.md and its acceptance criteria (section 11) before editing. Do not rewrite code first (M13 attempt 1 did, at 38 turns; the 25-turn attempt read first).
2. Grep first for the names the milestone uses (e.g. `glitch`, `endless`, `gameMode`, `debug`, `drone`). Groundwork may already exist: M14 found the glitch already in `sim.js`, so no game file needed changes.
3. Check the hook wiring in `js/main.js` for every `debug` and `window.SparkRun` function the criteria use.

## Making the change
- Add rule tables at module level in `sim.js` next to the existing endless constants, then add spawn, tick and state-output code in that order. Run `node --check js/sim.js` after the edits, before testing (M15 did this).
- Keep rendering out of sim milestones: new names in `drawDrone` must not throw; drawing them is a later milestone.

## Verifying a milestone
- Write a node harness that loads the real `js/endless.js` and `js/sim.js` (via `vm` with a stub `window`/`localStorage`), then check each criterion. This is faster than the browser for sim-only milestones.
- Add a soak run: random input over several endless seeds, checking invariants (positions on walkable live tiles) and no exceptions.
- Trace per tick before changing code when a value is unexpected (see pitfalls.md #3).
- For rendering or hook-surface changes, use the browser with page-error capture.

## Before declaring done
- Run `node --check` on every `js/*.js` file.
- Grep for `Math.random`, `eval(`, `new Function`, and `https?://` in index.html, css and js. The game must be deterministic and self-contained.
- Run a browser check per acceptance criterion, with page-error capture, when the milestone touches anything the browser loads. Confirm zero errors.
- Smoke-test classic and a few random endless runs to confirm nothing throws.
- Check classic regressions when a change touches shared code (`reset`, `step`, `tileAt`, `refreshDerived`, `getState`). M15 checked classic drone count after `clearDrones` (4) and `gameMode` values.
- Check determinism with fresh browser state.
- Recheck the verifier's failure list against your criteria list. Any criterion that crashes must be fixed, not explained away.

## Tooling notes
- Compound shell commands (heredocs, quoted `&&` chains, variables) were blocked for approval in M14. Write scripts with the file tools and keep Bash to simple commands.
- Put scratch scripts in the session scratchpad, not in the project.
