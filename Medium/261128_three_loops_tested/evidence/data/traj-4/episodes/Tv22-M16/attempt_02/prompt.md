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

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-16.6 [dom]: test crashed: page.evaluate: TypeError: S.debug.setChain is not a function

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_646471a363e48213 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build step)

Layout (lane root holds SPEC.md, index.html, css/style.css, js/*.js):
- `js/sim.js`: simulation in one IIFE closure. No DOM, no wall-clock time. Top constants: `W = 27, H = 29`,
  `DIRS`, `OPP`, `ORDER`, `NAMES` (drone type names, ~line 36-41). Key functions: `createSim` (state `s`,
  ~line 52), `reset(opts)`, `startOverload` (~line 64), `chooseDir(d)` (~line 74), `updateSpark` (~line 85),
  `chaseTarget(d)` (~line 99), `die()`, `refreshDerived`, `endlessTick` (endless drone AI, glitch step,
  collisions), and `sim.debug` (test hooks).
- `js/endless.js`: endless templates (six 27x16 chunks S, A-F, with wall borders), `mulberry32`, template
  parsing. Drone markers `H L Z F W` in templates become endless drones. Exposed as `window.SparkEndless`.
  Loaded from index.html before the other scripts.
- `js/main.js`: page shell and loop. Builds `window.SparkRun` (reset, step, getState, debug, endless, view3d).
  Its `debug` object wraps every `sim.debug` key (~lines 278-280), so new keys need no main.js edit.
  Endless snapshot is `endless: sim.endless` (~line 298). The renderer is at `SparkRun.view3d`
  (e.g. `SparkRun.view3d.setView('3d')`), not at the top level.
- `js/render.js` (2D canvas) and `js/view3d.js` (3D) read sim state only. The 3D drone loop is ~lines 155-172
  of view3d.js. `drawDrone` in render.js falls back safely for unknown drone names.
- `js/audio.js`, `css/style.css`: not touched through M15.

Hook wiring:
- Add a test hook by adding it to `sim.debug` in sim.js. main.js picks it up automatically.
- `setFlags` in `sim.debug` takes a flag object (`invulnerable`, `freezeDrones`, `freezeGlitch`, ...). Flags
  persist until `reset`. New flags go there.
- Classic mode must stay unchanged. Guard endless-only behaviour with `gameMode === 'endless'`.
- Classic `reset()` gives `gameMode: 'classic'`, `endless: null`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- Drone hooks (M15): `debug.spawnDrone(type, tileX, tileY, dir?)` returns the new id, or null outside endless.
  `setDrone` takes a numeric id in endless and a name in classic. `clearDrones` empties endless drones only
  in endless mode.

Endless state (`s.endless`):
- M14: `glitchY`, `glitchSpeed`, `freezeGlitch`, `distance`, `bestDistance` (one shared distance helper).
- M15: `s.drones` is kept ordered by `id`. Drones spawn from markers as chunks generate, row-major, with
  increasing ids. `droneLost` is now live: glitch kills emit it (it was inert before M15).
- Drone AI in endless (M15): hunter speed 6.5 and chases Spark's tile. Sleeper wakes at Manhattan <= 6 and
  sleeps again beyond 12. Lancer has a 12-tile sight range and charges along a line. Frightened speed is 4.
  Frozen drones are handled inside `endlessTick` (see pitfalls.md).

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

- **Missing debug hook = whole criteria fail.** M13 attempt 01 passed 120/123: AC-13.4, 13.5 and 13.6 crashed
  with `S.debug.clearDrones is not a function`. Every hook named in the spec or used by the verifier must exist
  on `sim.debug` with the exact name. Grep the spec for `debug.` and `SparkRun.` names and check each one.
- **Freeze flags must stop the whole drone AI, not only movement.** M15 attempt 01 passed 135/136. AC-15.3
  failed: a sleeper on Spark's tile woke during `freezeDrones` and killed him. The wake/move loop in
  `endlessTick` ignored the flag. Fix (attempt 02): run the wake and move loop only when
  `!s.flags.freezeDrones`. Collision checks still run, so a frozen active drone can still kill, and a frozen
  asleep drone stays harmless. Targets are still computed. SPEC section 6 says frozen drones neither move nor
  change state. Self-check: place a drone on Spark's tile with `freezeDrones: true` and step.
- **Self-checks can pass while the verifier fails.** Attempt 01's 23/23 self-check missed the frozen-sleeper
  case. Add a case for every flag in the spec's hook table, including the combined cases.
- **Uncaught render exceptions are failures.** In endless mode `view3d.js` looped over a fixed 29 rows of an
  empty tile array and threw. Renderers must iterate over the tiles that exist. Run a render pass in the new
  mode, including 3D with drones present, and check for page errors.
- **Classic regressions when touching shared code.** Debug or helper changes must be no-ops in classic mode.
  Example: `clearDrones` empties drones only in endless mode, because classic code assumes four drones.
- **Undefined constants.** Attempt 01 referenced `EDRONE_SPEED_FRIGHT`, which did not exist. Use `node --check`
  and grep new constant names before running tests. Literal values are acceptable if they match the spec.
- **Test-setup mistakes look like code bugs.** Check the expectation against the maze and the spec before
  changing code:
  - Glitch placed north of Spark (y -13.6 vs Spark -2) killed Spark on contact. Put the glitch a little south
    of Spark (M14 used -1.9) and keep `glitchY - y >= 0.5`.
  - A glitch can kill Spark around tick 240 during a long run. Use `freezeGlitch` when testing drones.
  - A lancer 14 tiles away stays idle because sight range is 12. Place test lancers within 12 tiles.
  - A wall in template S stopped Spark one tile early. Check the maze first.
  - The scatter-to-chase switch lands on the 360th playing tick. AC-3.8 allows +-1.
  - Speed steps: `playTicks` counts ticks before the current one, so the first 2.25 speed appears on the 601st
    playing tick, not the 600th.
  - A glitch can pass Spark during a long `step(100)` when a wall blocks him. Re-place Spark every ~100 ticks.
- **Template geometry.** Every endless template must be exactly 27 columns by 16 rows with wall borders, so
  Spark cannot tunnel out. Validate with a quick check after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** Death for the glitch uses `death` with `{cause:'glitch', lives:0}`
  and reuses the 90-tick `dying` then `gameOver` path.

## spec_notes.md
# Spec details that were easy to misread (SDD v1.2, sections 6, 11 and 14)

- Endless mode (OVERFLOW, section 14) starts with chunks 0-2 and `topRow = -47`. Chunk 0 is template `S`.
- Template sequence uses `mulberry32(seed + 1000)`, one draw per chunk. Chunk generation stops when
  `topRow <= player.y - 40`.
- Endless start: `lives` 1, `level` 1, `bitsRemaining` -1, `gameMode` 'endless'. Spark starts at (13, -2) facing up.
- Spark speed: 7.5 tiles/s. In the first 8 ticks Spark moves about 1 tile. Along an open corridor he covers
  7.5 tiles in 60 ticks. Do not confuse this with the glitch speed.
- Glitch (section 14, M14), passing 129/129: speed is `min(6, 2 + 0.25 * floor(playTicks / 600))` tiles/s,
  tripled while `glitchY - player.y > 20`. It moves only in `playing` phase. Contact kill when
  `glitchY - player.y < 0.5`, which ignores invulnerability.
- Hook contract (section 6): `debug.setFlags` updates only the flags given and they persist until `reset`.
  `freezeDrones`: drones do not move or change state, but targets are still computed. `invulnerable`: active
  drones cannot kill Spark.
- Sleeper (M15): wakes at Manhattan distance <= 6 and sleeps again beyond 12. A sleeper on Spark's tile is
  harmless while frozen.
- Lancer (M15): idle outside its 12-tile sight range.
- Projection (section 11): `depth < 0.05` means no projection. Scatter-to-chase switch is about tick 360
  of play, within +-1 tick.
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.
- Criterion IDs are grouped by milestone (AC-13.x, AC-14.x, AC-15.x). Hook-contract criteria name exact
  `debug.` / `SparkRun.` identifiers, which must match the spec exactly. Tags like [hook-contract] and [ai]
  in criteria mark what the verifier checks.

## workflow.md
# Workflow that worked for milestone work

1. Read the SPEC.md sections for the current milestone, then inspect the current workspace state. The workspace
   persists between attempts, and most of a milestone may already exist.
   Costs seen: M13 attempt 02 took 23 turns and $0.12 against 48 turns and $0.28 for attempt 01.
   M14 attempt 01 (129/129) took 27 turns and $0.036. M15 attempt 01 took 41 turns and $0.218 (135/136).
   M15 attempt 02 took 12 turns and $0.009 (136/136) by fixing only the failing case.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap
   (a missing name, a crash, a wrong value, a flag that is not honoured). Fix only those gaps first.
3. Make small, targeted edits with the Edit tool. Keep classic behaviour unchanged.
4. Self-check: write a test script that exercises each criterion, including every flag in the hook table,
   and runs a classic regression pass. Drive `index.html` through a headless browser (Playwright via a file://
   URL has worked for M14 and M15) so `window.SparkRun` and the render path are both exercised. Run soak
   checks for invariants over many ticks. When a check fails, check the expectation against the spec and
   the maze before changing code.
5. Test setup: `reset()` starts in the `ready` phase, so the game does not advance. Pass `phase: 'playing'`
   in the reset options (`reset({ mode: 'endless', phase: 'playing' })`) when a test needs to play.
6. Tooling: write scratch scripts with the Write tool into a scratch directory outside the game files, and edit
   them with Edit. Compound shell commands (`cd ... && sed -i ...`, long heredocs) were rejected by the
   permission check. Run one simple command at a time.
7. Final report: list the changed files, say what was verified by your own checks, and state that the verifier
   decides acceptance.
