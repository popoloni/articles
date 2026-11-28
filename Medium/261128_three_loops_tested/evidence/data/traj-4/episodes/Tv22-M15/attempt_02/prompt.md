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

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-15.3 [ai]: an asleep sleeper on Spark's tile is harmless (drones frozen with debug.setFlags({ freezeDrones: true }): per SPEC 6 they neither move nor change state): expected "playing", got "dying"

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_c041c0440a0e450af (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build step)

Layout (lane root holds SPEC.md, index.html, css/style.css, js/*.js):
- `js/sim.js`: simulation, one IIFE closure, no DOM and no wall-clock time. Holds MAZE, state `s`,
  `reset(opts)`, tick logic, `tileAt`, drone and chain logic, collisions (`die()`). `sim.debug` is the test-hook object.
  Endless logic lives in `endlessTick`; the glitch step runs there after the overload countdown (M14).
- `js/endless.js`: endless-mode data. Six 27x16 chunk templates (S, A-F) with wall borders, `mulberry32`,
  template parsing (drone markers become bits). Exposed as `window.SparkEndless`. Loaded from index.html
  before the other scripts.
- `js/main.js`: page shell and loop. Builds `window.SparkRun` (reset, step, getState, debug). Its `debug`
  object wraps every `sim.debug` key (copied around lines 278-280), so new keys in `sim.debug` are exposed
  automatically. The endless snapshot is returned as `endless: sim.endless` (~line 298).
- `js/render.js` (2D) and `js/view3d.js` read the maze tiles. Classic code assumes the 29-row grid.
- `js/audio.js`, `css/style.css`: not touched by M13 or M14.

Hook wiring:
- Adding a test hook means adding it to `sim.debug` in sim.js. main.js picks it up, so no main.js edit is needed.
- `setFlags` in `sim.debug` takes a flag object; new flags such as `freezeGlitch` go there.
- Classic mode must stay unchanged. Guard endless-only behaviour with `gameMode === 'endless'`.
- Classic `reset()` gives `gameMode: 'classic'` and `endless: null`. Endless reset is `reset({ mode: 'endless' })`.

Endless state (M14 additions in `s.endless`):
- `glitchY`, `glitchSpeed`, `freezeGlitch` flag, `distance` and `bestDistance` (updated on every playing tick
  and in `setPlayer`, via one shared distance helper).
- `droneLost` check exists but is inert until endless drones arrive (M15).

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

- **Missing debug hook = whole criteria fail.** M13 attempt 01 passed 120/123. AC-13.4, 13.5 and 13.6 crashed
  with `S.debug.clearDrones is not a function`. Any hook named in the spec or used by the verifier must exist
  on `sim.debug` with the exact name (`setGlitch`, `freezeGlitch`, `clearDrones`, ...). Grep the spec for `debug.`
  names and check each one exists before finishing.
- **Uncaught render exceptions are failures.** In endless mode `view3d.js` looped over a fixed 29 rows of an
  empty tile array and threw. Renderers must iterate over the tiles that exist, not hard-coded classic sizes.
  Run a render pass in the new mode and check for page errors.
- **Classic regressions when touching shared code.** Debug or helper changes must be no-ops in classic mode.
  Example: `clearDrones` empties drones only in endless mode, because classic code assumes four drones.
- **Test-expectation mistakes look like code bugs.** Several self-checks failed because of the harness, not the game:
  - A wall in template S stopped Spark one tile early (expected position was wrong). Check the maze first.
  - The scatter-to-chase switch lands on the 360th playing tick; AC-3.8 allows +-1.
  - Speed steps: `playTicks` counts ticks *before* the current one, so the first 2.25 speed appears on the
    601st playing tick, not the 600th.
    Use `freezeGlitch` and place the glitch a little south of Spark (M14 used -1.9 with a margin).
  - A glitch can pass Spark during a long `step(100)` when a wall blocks him. Re-place Spark every ~100 ticks.
  Before changing code, check the expectation against the maze and the spec's tolerance.
- **Template geometry.** All endless templates must be exactly 27 columns by 16 rows with wall borders, so Spark
  cannot tunnel sideways out of the maze. Validate with a quick check script after editing `endless.js`.
- **Glitch kill must bypass invulnerability.** The glitch contact kill ignores `invulnerable`. Death for the
  glitch uses `death` with `{cause:'glitch', lives:0}` and reuses the 90-tick `dying` then `gameOver` path.

## spec_notes.md
# Spec details that were easy to misread (SDD v1.2, sections 11 and 14)

- Endless mode (OVERFLOW, section 14) starts with chunks 0-2 and `topRow = -47`. Chunk 0 is template `S`.
- Template sequence uses `mulberry32(seed + 1000)`, one draw per chunk. Chunk generation stops when
  `topRow <= player.y - 40`.
- Endless start: `lives` 1, `level` 1, `bitsRemaining` -1, `gameMode` 'endless'. Spark starts at (13, -2) facing up.
- Spark speed: 7.5 tiles/s. In the first 8 ticks Spark moves about 1 tile; along an open corridor he covers
  7.5 tiles in 60 ticks. Do not confuse this with the glitch speed below.
- Glitch (section 14, M14), as implemented and passing 129/129: speed is `min(6, 2 + 0.25 * floor(playTicks / 600))`
  tiles/s, tripled while `glitchY - player.y > 20`. It moves only in `playing` phase. Contact kill when
  `glitchY - player.y < 0.5`, which ignores invulnerability.
- Projection (section 11 render rules): `depth < 0.05` means no projection. Scatter-to-chase switch is
  about tick 360 of play, within +-1 tick.
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.
- Criterion IDs are grouped by milestone (AC-13.x, AC-14.x). Hook-contract criteria name exact `debug.` /
  `SparkRun.` identifiers; those names must match the spec exactly.

## workflow.md
# Workflow that worked for milestone work

1. Read SPEC.md sections for the current milestone, then inspect the current workspace state first.
   The workspace persists between attempts. Most of a milestone is often already present from an earlier
   attempt. M13 attempt 02 took 23 turns and $0.12 against 48 turns and $0.28 for attempt 01.
   M14 attempt 01 (all 129 checks passed) took 27 turns and $0.036.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap
   (a missing name, a crash, a wrong value). Fix only those gaps first.
3. Make small, targeted edits with the Edit tool. Keep classic behaviour unchanged.
4. Self-check: write a test script that exercises each criterion and runs a classic regression pass.
   Drive `index.html` through a headless browser (Playwright via a file:// URL worked for M14) so the
   `window.SparkRun` API and render path are both exercised. Use soak runs for invariants over many ticks.
   Check the expectation against the spec before changing code when a check fails.
5. Keep scratch scripts out of the deliverable directories, in the scratchpad. Writing them with the Write tool
   worked reliably. Long shell heredocs and compound commands such as `cd ... && sed -i ...` were rejected
   by the permission check; use the Edit tool on the script instead.
6. Final report: list the changed files and say what was verified by your own checks. State that the verifier
   decides acceptance.
