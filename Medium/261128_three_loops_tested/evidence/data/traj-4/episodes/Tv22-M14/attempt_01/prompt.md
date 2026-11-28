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

Memory store mem_6c19b71c1c2e7a56 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build step)

Layout (lane root holds SPEC.md, index.html, css/style.css, js/*.js):
- `js/sim.js`: simulation, one IIFE closure, no DOM and no wall-clock time. Holds MAZE, state `s`,
  `reset(opts)`, tick/schedule logic, `tileAt`, drone and chain logic. `sim.debug` is the test-hook object.
- `js/endless.js`: endless-mode data. Six 27x16 chunk templates (S, A-F) with wall borders, `mulberry32`,
  template parsing (drone markers become bits). Exposed as `window.SparkEndless`. Loaded from index.html
  before the other scripts.
- `js/main.js`: page shell and loop. Builds `window.SparkRun` (reset, step, getState, debug). Its `debug`
  object is a wrap of `sim.debug` (copied key by key around line 278-280), so any new key added to
  `sim.debug` is exposed automatically. The endless snapshot is returned as `endless: sim.endless` (~line 298).
- `js/view3d.js` and the 2D renderer read the maze tiles. They assume the classic 29-row grid.
- `js/audio.js`, `css/style.css`: unchanged by M13.

Hook wiring:
- Adding a test hook means adding it to `sim.debug` in sim.js. main.js picks it up, so no main.js edit is needed.
- Classic mode must stay unchanged. Guard endless-only behaviour with `gameMode === 'endless'`.
- Classic `reset()` gives `gameMode: 'classic'` and `endless: null`. Endless reset is `reset({ mode: 'endless' })`.

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

- **Missing debug hook = whole criteria fail.** M13 attempt 01 passed 120/123. AC-13.4, 13.5 and 13.6 crashed
  with `S.debug.clearDrones is not a function`. Any hook named in the spec or used by the verifier must exist
  on `sim.debug` with the exact name. Grep the spec for `debug.` names and check each one exists before finishing.
- **Uncaught render exceptions are failures.** In endless mode `view3d.js` looped over a fixed 29 rows of an
  empty tile array and threw. Renderers must iterate over the tiles that exist, not hard-coded classic sizes.
  Run a render pass in the new mode and check for page errors.
- **Classic regressions when touching shared code.** Debug or helper changes must be no-ops in classic mode.
  Example: `clearDrones` empties drones only in endless mode, because classic code assumes four drones.
- **Test-expectation mistakes look like code bugs.** Attempt 01 and 02 each had a failing self-check that was
  the harness's fault: a wall at (13,-6) in template S stopped Spark at (13,-5), and the scatter-to-chase switch
  lands on the 360th playing tick (AC-3.8 allows +-1). Before changing code, check the expectation against
  the maze and the spec's tolerance.
- **Template geometry.** All endless templates must be exactly 27 columns by 16 rows with wall borders, so Spark
  cannot tunnel sideways out of the maze. Validate with a quick check script after editing `endless.js`.

## spec_notes.md
# Spec details that were easy to misread (SDD v1.2, sections 11 and 14)

- Endless mode (OVERFLOW, section 14) starts with chunks 0-2 and `topRow = -47`. Chunk 0 is template `S`.
- Template sequence uses `mulberry32(seed + 1000)`, one draw per chunk. Chunk generation stops when
  `topRow <= player.y - 40`.
- Endless start: `lives` 1, `level` 1, `bitsRemaining` -1, `gameMode` 'endless'. Spark starts at (13, -2) facing up.
- Speed: 7.5 tiles/s. In the first 8 ticks Spark moves about 1 tile, and along an open corridor 7.5 tiles in 60 ticks.
- Projection (section 11 render rules): `depth < 0.05` means no projection. Scatter-to-chase switch is
  about tick 360 of play, within +-1 tick.
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.

## workflow.md
# Workflow that worked for milestone work

1. Read SPEC.md sections for the current milestone, then inspect the current workspace state first.
   The workspace persists between attempts. In M13 attempt 02 most of the milestone was already present from
   attempt 01, so the run took 23 turns and $0.12, against 48 turns and $0.28 for attempt 01.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap
   (a missing name, a crash, a wrong value). Fix only those gaps first.
3. Make small, targeted edits with the Edit tool. Keep classic behaviour unchanged.
4. Self-check: write a test script that exercises each criterion and runs a classic regression pass.
   Run the render path too. Use soak runs for invariants over many ticks.
5. Keep scratch scripts out of the deliverable directories. Writing them with the Write tool worked more
   reliably than long shell heredocs, which were rejected for quoting or compound-command reasons.
6. Final report: list the changed files and say what was verified by your own checks. State that the verifier
   decides acceptance.
