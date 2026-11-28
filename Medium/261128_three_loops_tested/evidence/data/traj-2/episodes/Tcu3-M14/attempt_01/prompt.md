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

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_8fb06f234172409a (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build step)

## Layout and wiring
- `index.html` loads the scripts. `js/endless.js` must load BEFORE `js/sim.js` (added in M13).
- `js/sim.js` (~800+ lines): pure simulation, no DOM, no wall-clock time. Contains MAZE, `mulberry32`, `speedTable`, `modeSchedule`, `reset`, `step`, `tileAt`, and the `debug` object. Classic and endless share `reset`/`step`; endless state lives in `state.endless` (`gameMode: 'classic' | 'endless'`).
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11), chunk generator with `mulberry32` (spec 14.2), and a parser that turns drone markers into `.`.
- `js/main.js`: builds `window.SparkRun`. The `debug` object is made by wrapping every key of `sim.debug` (`Object.keys(sim.debug).forEach(...)`, ~line 278). `SparkRun.reset`/`SparkRun.step` wrap `sim.reset`/`sim.step`. `endless: sim.endless` is exposed (~line 297).
- `js/render.js` (2D) and `js/view3d.js` (3D) read the state. view3d's loop over `s.tiles[r]` must be guarded: endless has `tiles = []`.
- `js/audio.js`, `css/style.css`: no game logic.

## Spec anchors (SPEC.md, sections read so far)
- Section 6: classic mode always keeps four drones.
- Section 11: acceptance criteria (AC-<milestone>.<n>, e.g. AC-13.4).
- Section 14: endless mode "OVERFLOW" (M13 onward). 14.2 generator, 14.11 templates.
- SPEC.md is ~73 KB; read it in offset/limit chunks, then only the section you need.

## Endless state facts (M13, verified)
- `reset({mode:'endless', seed, phase, loadout})`: gameMode 'endless', lives 1, level 1, bitsRemaining -1, Spark at (13,-2) facing up.
- A classic `reset()` gives gameMode 'classic' and `endless: null`.
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated rows, and discarded rows.
- Chunks are generated on reset and after each tick while `topRow > player.y - 40`; each emits a `chunk` event.
- Column 13 has a wall at row -6, so Spark turning up stops at (13,-5).

## pitfalls.md
# Pitfalls that failed the verifier

## 1. Debug hooks missing (M13 attempt 1: 120/123)
- Verifier crashed on `S.debug.clearDrones is not a function` (AC-13.4, 13.5, 13.6).
- Cause: `window.SparkRun.debug` is generated only from keys that exist on `sim.debug` (main.js wrap loop). The hook was never defined.
- Fix (attempt 2): add `clearDrones()` to `sim.debug`. In endless mode it empties `drones` and refreshes derived state, with no events and no score. In classic mode it is a no-op, because classic keeps its four drones (spec 6).
- Rule: every debug function a criterion calls must exist on `sim.debug` before the run. Grep the spec and the verifier's calls against `sim.debug` keys.

## 2. Self-checks that passed but missed the real surface
- Attempt 1 said "all checks pass" while the verifier still failed. Its checks never called the debug hooks the verifier uses.
- Check the public hook surface (`window.SparkRun.*`) against what the criteria call, not just the game behaviour.

## 3. Test-script geometry errors (not game bugs)
- Spark stops at a wall (column 13, row -6), so a 4-tick window never reaches the bits at (13,-3). Use the real maze geometry and enough ticks.
- Determinism checks across pages fail if `highScore` (persisted via localStorage) differs. Exclude `highScore` or use fresh browser state.

## 4. Renderer crash in endless mode
- view3d.js iterates `s.tiles[r][c]` for all rows. Endless has `tiles = []`, so this throws in 3D. Guard the loop when `gameMode === 'endless'`.
- Verify by rendering 3D during an endless game with random input and checking for page errors.

## workflow.md
# Workflow that reached 123/123 with fewer turns

## Start of a milestone
1. Read the milestone's section of SPEC.md and its acceptance criteria (section 11) before editing. Attempt 2 (25 turns) did this; attempt 1 (38 turns) rewrote code first.
2. Read the existing modules that the milestone touches (`js/endless.js`, `js/sim.js`, `js/main.js`). Grep first for names the milestone uses (e.g. `endless`, `gameMode`, `debug`). Groundwork may already exist.
3. Check the hook wiring in `js/main.js` for every `debug` and `window.SparkRun` function the criteria use.

## Before declaring done
- Run `node --check` on every `js/*.js` file.
- Grep for `Math.random`, `eval(`, `new Function`, and `https?://` in index.html, css and js. The game must be deterministic and self-contained.
- Run a browser check per acceptance criterion, with page-error capture. Confirm zero errors.
- Check classic regressions when a change touches shared code (`reset`, `step`, `tileAt`).
- Check determinism with fresh browser state.
- Recheck the verifier's failure list against your criteria list. Any criterion that crashes must be fixed, not explained away.

## Tooling notes
- Compound shell commands (heredocs, `&&` chains with quoting, variables) were blocked for approval. Use the file Write/Edit tools for scripts, and keep Bash calls to single simple commands.
- Keep a single `node --check` call short; a compound loop with a variable was also blocked.
