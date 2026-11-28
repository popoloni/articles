You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

STRATEGY: REPAIR. Previous attempts on milestone M14 — The glitch stopped making progress. Do not rewrite or refactor working code. Work only on the failing criteria listed below, one at a time:
1. Re-read the relevant part of SPEC.md.
2. Reproduce the failure with a small node + Playwright script against index.html?test=1 using window.SparkRun (debug functions and step()).
3. Find the root cause in the code and fix it.
4. Re-run your reproduction, then move to the next criterion.

Diagnosis from the controller: failures concentrate in the classes glitch.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-14.2 [glitch]: catch-up triples the speed while glitchY - player.y > 20: expected 18, got 6

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_3cdd0fa849604d28 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase map (M13 onward)

Spec: SPEC.md (SDD v1.2, section 14 = endless mode OVERFLOW, milestones M13–M20). Treat it as read-only.

## Files
- `js/sim.js` (~800 lines): pure simulation, no DOM or wall clock. Holds MAZE, TEMPLATES, the endless world, `reset`, `tileAt`, collisions, scoring, and the `debug` object.
- `js/main.js`: page shell, real-time loop, input, HUD, 3D controls. Builds `window.SparkRun`.
  - `window.SparkRun.debug` is a pass-through of every member of `sim.debug`.
  - `window.SparkRun.endless.tileAt(x, y)` calls `sim.endlessTileAt`.
  - `window.SparkRun.view3d.setView` lives under `view3d`, not at top level.
- `js/render.js`: 2D draw; reads `s.tiles` and `s.drones` directly.
- `js/view3d.js`: 3D view; reads the sim state the same way.
- `js/audio.js`, `css/style.css`, `index.html`.

## Endless world (section 14)
- `TEMPLATES` holds `S` (start) and `A`–`F`. Each is 16 rows of 27 characters. The classic MAZE is 29 rows of 27 characters.
- Chunk 0 is `S`. Later chunks come from `mulberry32(seed + 1000)`. Generation runs only while `topRow > player.y - 40`.
- Each generated chunk emits a `chunk` event.
- Spark starts in template S. Its wall at row y = -6 limits short movement tests.
- Spark moves at 7.5 tiles/s, which is 1 tile per 8 ticks.
- `reset({mode:'endless'})` gives `gameMode 'endless'`, lives 1, level 1, `bitsRemaining -1`. A classic `reset()` gives `gameMode 'classic'` and `endless: null`. `highScore` persists across resets by design.

## Debug hooks used by the verifier
- The verifier calls hooks on `window.SparkRun.debug`, which mirrors `sim.debug`. Every hook a criterion calls must exist in `sim.debug`, or the criterion crashes.
- Known hooks include `eatBits(n)`, `clearDrones()`, and `clearDrones` added in M13.

## pitfalls.md
# Pitfalls that cost verifier passes

## 1. Missing debug hook = whole criterion fails (M13, attempt 1)
- Attempt 1 scored 120/123. AC-13.4, 13.5 and 13.6 crashed with `S.debug.clearDrones is not a function`.
- Cause: the endless work added the world logic but never added `clearDrones` to `sim.debug`.
- Fix (attempt 2): add `clearDrones()` to the `debug` object in `js/sim.js`. In an endless game it empties `drones` and refreshes derived state, with no events and no score. In a classic game it does nothing. `main.js` passes it through automatically.
- Rule: before finishing, list every `debug.*` name that the spec's acceptance criteria and test hooks use, and confirm each one exists in `sim.js`. Do not assume it.

## 2. Self-checks can pass while the verifier fails
- Attempt 1's own harness reported all M13 checks passing, yet the verifier crashed on three of them. The harness never called `clearDrones`.
- Self-checks must exercise the same hook names and call paths as the acceptance criteria, not just the feature logic.

## 3. Test-script mistakes that look like game bugs
- Attempt 1 expected wrong counts: it ate 232 collectibles where the test needed 233, and expected 419 overload ticks where 420 is correct on the tick the core is eaten. Re-derive expected values from the spec before blaming the game.
- Calling `setView` on the wrong object (it is `SparkRun.view3d.setView`) gave `TypeError`. Check the object path against main.js.

## 4. Movement tests blocked by walls
- Spark's start column hits a wall at y = -6 in template S. Keep movement checks short, or they will stop early and look like failures.

## workflow.md
# Workflow for implementing SPARK RUN milestones

## Start
1. Read SPEC.md in full, at least the sections for the current milestone and section 14 for endless work. The spec is long (~73 KB), so read it in chunks.
2. Read `js/sim.js` and `js/main.js` before editing. Existing endless code may already be present; attempt 2 found most of M13 already done and needed only one hook.
3. Grep for the milestone's identifiers (`endless`, `gameMode`, `debug`) to see what exists before writing new code.

## Editing
- Keep the sim free of DOM and wall-clock use. Changes to `sim.js` reach the page through `main.js`.
- Add new test hooks to `sim.debug` in `sim.js`. `main.js` exposes them, so no extra wiring is needed there.
- Template and maze data must be exact width (27 columns). Verify with a short node check that parses the `TEMPLATES` and `MAZE` literals.

## Shell and tooling limits seen in these sessions
- Bash heredocs containing braces plus quotes were rejected. Write helper scripts with the file-write tool and run them with `node`.
- `cd` out of the working directory is blocked. Run commands from the working directory with absolute paths.
- `sed -i` on scratch files was rejected. Use the edit tool for small text changes.
- Keep scratch scripts in the session scratchpad, not in the project.

## Verification before finishing
- Run the node harness covering the milestone's acceptance criteria. Also run a classic-game regression sample (AC-2.x and similar) to catch breakage.
- Run a headless browser check for page errors and console errors. Confirm the hook names the verifier uses exist and are callable.
- Grep `js/` for `Math.random`, `eval(`, `new Function`, and `https?://`. None should appear.
- Report what you ran and what failed. Do not claim acceptance; the independent verifier decides it.
