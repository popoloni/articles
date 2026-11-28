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

Memory store mem_7f1cecc1fba2879d (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (workspace root)

- `SPEC.md`: the spec. Read-only, about 73 KB, so read it in ranges. Acceptance criteria are in §11. Endless mode is §14 (milestones M13–M20, headed `### M14 — ...` etc.; grep for the milestone heading).
- `index.html`: scripts load with `defer`. `js/endless.js` must load before `js/sim.js`.
- `js/sim.js` (~1050 lines): IIFE, no DOM, no wall clock. Classic `MAZE`, `mulberry32`, `speedTable`, `modeSchedule`, `overloadDuration`, `createSim` (~line 123), `tickOnce` (~750), `reset` (~796), `step` (~839), `input` (~846), `getState` (~911), `window.SparkSim`.
- Endless code in sim.js: `resetEndlessPositions`, `endlessTile` (~189), `updateSpark`, `endlessEat`, `updateDistance`, `addChunk`, `tileYOf`/`tileXOf`.
- `endlessPlayingTick` (~670) runs one playing tick in §14.4 order: Spark move and collect, glitch move and contact, drones (none before M15), overload timer. The glitch step is around line 690.
- `sim.debug` (near the end of sim.js) holds the test hooks, such as `setDrone`, `clearDrones`, `setGlitch`, `freezeGlitch`, `setChain`. Keep every hook a no-op in classic mode and make it emit no events and change no score.
- `js/endless.js`: 7 chunk templates S, A–F (27 columns × 16 rows, §14.11), a seeded generator, and loadout rules. Pure data and functions.
- `js/main.js`: real-time loop, input, HUD, overlay, 3D controls, test hook. `TEST_MODE` is on when the URL has `test=1`. `window.SparkRun` (~line 280) has `reset`, `step` (wraps `sim.step`), `getState`, `debug` and `endless.tileAt`. `debug` is built by wrapping every key of `sim.debug`, so a new sim hook is exposed automatically.
- `js/render.js`, `js/view3d.js`: read only classic `s.tiles` and `s.drones`. Endless state is not drawn. The 3D `step()` has no try/catch.
- `js/audio.js`: audio.

Reset and state:
- `reset({ mode: 'endless' })` starts an endless game. A plain `reset()` starts a classic game.
- `getState()` returns `gameMode`, plus an `endless` object (null in classic). The M13 `endless` object has 17 fields: beam, bestChain, bestDistance, bottomRow, chain, chunks, distance, fire, glitchSpeed, glitchY, loadout, overflows, pickups, playTicks, power, topRow, viewTop. M14 added `freezeGlitch` as a flag, set in `reset` and `setFlags`.
- Initialise every field you add to a state object. Otherwise it stays `undefined` (M13 `distance`).

## pitfalls.md
# Pitfalls that failed the verifier

- **Missing debug hooks crash whole criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" and failed AC-13.4/13.5/13.6 (120/123). Check every hook named in §14.10 exists, by name, before you finish.
- **Glitch speed reported vs applied (M14, AC-14.2).** Attempts 1 and 2 both stayed at 128/129 with "expected 18, got 6". Attempt 1 applied ×3 only to movement and reported the base speed. Attempt 2 could not reproduce the failure, changed nothing, and the criterion still failed. Attempt 3 passed 129/129 after `glitchSpeed` reported the effective speed (base × 3 during catch-up) and the glitch moved by that value / 60. A passing self-check is not enough: the verifier's expected value decides.
- **Check your own harness arithmetic.** M14 attempt 1 wrote a check with the wrong tick count and lost two edits to it. Derive expected values from the spec formula first. Speed reaches the cap of 6 only at playTicks ≥ 9600 (floor(9600/600) = 16, 2 + 0.25 × 16 = 6).
- **Harness phase.** The glitch does not move during `ready`, which lasts 120 ticks. Step until `phase === 'playing'` before measuring glitch movement.
- **Catch-up measurements drift.** Spark moving north leaves catch-up (glitchY − y ≤ 20), so long windows give smaller deltas (12.8 instead of 18). Hold Spark still, or measure per tick, when testing catch-up.
- **Chunk row mapping.** Use chunk index = floor(−y / 16) for rows y ≤ 0. A harness formula of `-(y+15)` was off by one chunk. Before changing the engine, check the failing expectation against the spec.
- **Walls block expected positions.** Spark stopping at (13, −5) was correct because a wall stops it (§5.6). Do not change the engine to reach a position the walls forbid.
- **Templates must be exact.** Copy §14.11 by script from SPEC.md, not by hand. Each row must be 27 characters, both edges walls, and rows must match the spec text.
- **Static checks scan comments too.** A header comment containing `Math.random` failed the AC-12.5 grep. Describe the rule in words. Keep banned tokens (`Math.random`, and also `Date.now`, `performance.now`, `setTimeout`, `setInterval` as a precaution) out of `js/` and `index.html`, comments included.
- **Classic regressions.** The M13 and M14 attempts ran only spot checks of M1–M12. Run a broader classic check before finishing.
- **3D view.** `step()` has no try/catch and its renderers read only classic fields. Endless code must not dereference classic-only fields.

## spec_details.md
# Spec details that were easy to misread (§14, endless mode)

- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, and Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`. Later chunks come from `mulberry32(seed + 1000)`. Add chunks while `topRow > player.y − 40`.
- **Overload:** the endless overload lasts 360 ticks.
- **Chain:** the chain breaks when Spark steps onto an emptied tile. Emit `chainBroken` with the chain length.
- **Turns:** turns happen at a tile centre. Walls stop Spark (§5.6). Reversing is allowed.
- **`tileAt`:** returns `null` for rows with y > 0. Rows below `glitchY + 2` also return `null` (discarded by the glitch).
- **Randomness:** all randomness must be seeded. `Math.random` is banned (AC-12.5).
- **Debug helpers** (such as `clearDrones`) must not emit events or change score.

Glitch (§14.4, M14):
- `glitchY` starts at 6 and moves only in `playing`, north: `glitchY −= v / 60`.
- `v = min(6, 2 + 0.25 × floor(playTicks / 600))`, multiplied by 3 while `glitchY − player.y > 20` (catch-up).
- The value reported as `glitchSpeed` in `getState` is the effective `v` including the ×3 during catch-up. This is the form that passed the verifier (M14 attempt 3). Re-read §14.4 and §14.10 for the exact wording before you edit.
- There is no setter for `playTicks`. To test the speed cap, step about 9600 playing ticks, with the glitch frozen during warm-up.
- Contact (implemented in M14, no verifier failure reported): when `glitchY − player.y < 0.5`, Spark dies with lives 0 and a `death` event `{ cause: 'glitch' }`. This ignores `invulnerable`. Dying then leads to gameOver after about 90 ticks.
- Drones the glitch passes emit `droneLost` (no endless drones exist before M15).
- M14 hooks: `setGlitch`, `freezeGlitch`, `setChain`.

## workflow.md
# Workflow that worked

- **Read the current workspace first.** In the second M13 attempt the endless engine already existed. That attempt found the one missing hook, added it, and passed 123/123 in 18 turns ($0.094). The first attempt took 43 turns ($0.485) and passed 120/123.
- **Use the verifier's failure lines as the checklist.** Each line gives the criterion ID, its category and the error. Fix those first, then re-run.
- **Do not close a failing criterion with "cannot reproduce, no change".** M14 attempt 2 did this and the verifier still failed at 128/129. If you cannot reproduce it, re-read the spec formula and the verifier's numbers, and make the code match the spec's literal wording, then re-check.
- **Check your own numbers before blaming the engine.** Wrong step counts and wrong expected values cost M14 attempt 1 two edits.
- **Keep shell commands simple.** Compound commands (`&&`, `|`, `;`), `cd` inside a compound, heredocs, and braces next to quotes were rejected or needed approval. Write scripts with the Write tool and run `node <file>` alone.
- **Playwright:** a script in the scratchpad that requires a local `node_modules/playwright` failed, because the workspace has none. Require Playwright by its global module name. Use `file://` with `?test=1`, collect page errors, and assert on `getState()`.
- **Node harness:** load `js/endless.js` then `js/sim.js` into a `vm` context with `window = {}`, then call `SparkSim.create` or the exposed hooks.
- **Step through phases before measuring:** title, then ready (120 ticks), then playing.
- **Step-by-step repro:** measure the per-tick delta, not only the total. This exposed the catch-up exit in M14 attempt 3.
- **Derive data by script:** extract templates and tables from SPEC.md by script, then compare them character by character.
- **Finish with a broader classic check.** Both M13 and M14 ran only spot checks of earlier milestones.
- **Results so far:** M13 — 120/123, then 123/123. M14 — 128/129, 128/129, then 129/129 (attempt 3). The sessions cover M13 and M14 only. Later milestones are untested.
