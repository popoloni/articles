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
- AC-14.2 [glitch]: catch-up triples the speed while glitchY - player.y > 20: expected 18, got 6

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_dd0804228126aa36 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (workspace root)

- `SPEC.md`: the spec. Read-only. About 73 KB, so read it in ranges with offset/limit. Acceptance criteria are in §11. Endless mode is §14 (added in SDD v1.2, milestones M13–M20).
- `index.html`: loads scripts with `defer`. Order matters: `js/endless.js` must load before `js/sim.js`.
- `js/sim.js` (~800 lines): simulation, IIFE, no DOM, no wall clock. Holds the classic MAZE, `mulberry32`, `speedTable`, `modeSchedule`, overload, `tickOnce`, `reset`, `getState`, and the `debug` helper object (`S.debug.*` in verifier errors).
- `js/endless.js` (added in M13): the 7 chunk templates S, A, B, C, D, E, F (27 columns × 16 rows, §14.11), a seeded generator, and loadout rules. Pure data and functions.
- `js/main.js`: real-time loop, input, HUD, overlay, 3D controls, and the test hook. `TEST_MODE` is on when the URL has `test=1`. It exposes `SparkRun.endless.tileAt`.
- `js/render.js`, `js/view3d.js`: read only the classic `s.tiles` and `s.drones`. Endless state is not drawn by these.
- `js/audio.js`: audio.

Reset and state:
- `reset({ mode: 'endless' })` starts an endless game. A plain `reset()` starts a classic game.
- `getState()` returns `gameMode`, plus an `endless` object (or `null` in classic). In M13 the `endless` object has 17 fields: beam, bestChain, bestDistance, bottomRow, chain, chunks, distance, fire, glitchSpeed, glitchY, loadout, overflows, pickups, playTicks, power, topRow, viewTop.
- When you add a field to a state object, initialise it. In M13, `distance` was never initialised and stayed `undefined`.

## pitfalls.md
# Pitfalls that failed the verifier

- **Missing debug hooks crash whole criteria.** The M13 attempt that lacked `clearDrones` failed AC-13.4, 13.5 and 13.6 with "S.debug.clearDrones is not a function" (120/123). Every hook named in §14.10 must exist before you finish. Check the list against the code by name, and keep the hook a no-op in classic mode.
- **Static checks scan comments too.** A header comment containing the literal `Math.random` failed the static grep for the no-Math.random rule (AC-12.5). Describe the rule in words ("seeded randomness only"). Do not write banned tokens anywhere in `js/` or `index.html`.
- **Uninitialised state fields.** `newEndless` left `distance` undefined, so it never updated. Initialise every field that `getState` reports.
- **Chunk row mapping.** Use the §14 mapping (chunk index = floor(-y / 16) for rows y ≤ 0). A test-harness formula with `-(y+15)` was off by one chunk. Before "fixing" the engine, check the failing expectation against the spec.
- **Expected positions can be blocked by walls.** Spark stopping at (13, −5) was correct because a wall stops it there under the turn/stop rule (§5.6). Do not change the engine to hit a position the walls forbid.
- **Templates must be exact.** Copy §14.11 templates by script from SPEC.md, not by hand. Check that every row is 27 characters, both edges are walls, and the rows match the spec text.
- **Classic regressions.** Neither attempt re-ran the full M1–M12 criteria. Only spot-checks were run. Run a broader classic check before finishing.
- **3D view.** `step()` in the 3D view has no try/catch, and its renderers read only classic fields. Stepping an endless game in 3D view threw no errors in the check. Keep endless code from dereferencing classic-only fields in the renderers.

## spec_details.md
# Spec details that were easy to misread (§14, endless mode)

- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, and Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`. Later chunks come from `mulberry32(seed + 1000)`. Chunks are added while `topRow > player.y − 40`.
- **Overload:** the endless overload lasts 360 ticks.
- **Chain:** the chain breaks when Spark steps onto an emptied tile. Emit a `chainBroken` event with the chain length.
- **Turns:** turns happen at a tile centre. Walls stop Spark (§5.6). Reversing is allowed.
- **`tileAt`:** returns `null` for rows with y > 0.
- **Randomness:** all randomness must be seeded. `Math.random` is banned (AC-12.5).
- **Event and score rules:** debug helpers, such as `clearDrones`, must not emit events or change score.

## workflow.md
# Workflow that worked

- **Read the current workspace first.** In the second M13 attempt, the endless engine already existed. That attempt read the code, found the one missing hook, added it, and passed 123/123 in 18 turns ($0.094). The first attempt took 43 turns ($0.485) and passed 120/123.
- **Use the verifier's failure lines as the checklist.** Each line gives the criterion ID, its category, and the error. Fix those first, then re-run.
- **Keep shell commands simple.** Compound commands with quotes, braces, or heredocs were rejected ("expansion obfuscation") or needed approval. Write scripts with the Write tool, then run `node <file>` alone.
- **Browser checks:** use Playwright from `file://` with `?test=1`. Collect page errors, and assert on `getState()`. Add a 3D-view step check.
- **Check your own harness.** Harness bugs (wrong formula, indexing an object as an array, a missing `window` property) caused false failures in the first attempt. Fix the harness, then re-check the spec.
- **Do not hand-copy data from the spec.** Extract it with a script, then compare it character by character.
- **Notes:** these sessions cover M13 only. Lessons for M14+ are not yet tested.
