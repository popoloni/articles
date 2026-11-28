You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M17 — Chains and the overflow. Make every acceptance criterion of M17 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M17.

Acceptance criteria of M17 (from SPEC.md section 11):
- **AC-17.1** [scoring] `chain` counts bits; bit values are 10, 20, 30 and 40 by chain band, as in 14.6.
- **AC-17.2** [scoring] Entering an empty tile breaks the chain (`chainBroken` with its length); cores and pickups neither add to nor break it.
- **AC-17.3** [scoring] Reaching 256 triggers the overflow: every drone destroyed for +100 each, `overflows` +1, chain back to 0, event `overflow`.
- **AC-17.4** [scoring] `bestChain` keeps the longest chain of the game; a new game starts with `chain` and `bestChain` 0.
- **AC-17.5** [a11y] `#announcer` says `Overflow`, and `#hud-chain` follows `chain`.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_db4ef58fad109eb7 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (plain JS, no build step)

Layout (lane root: SPEC.md, index.html, css/style.css, js/*.js):
- `js/sim.js`: simulation in one IIFE, no DOM. `W = 27, H = 29`, `NAMES` (~line 41). `createSim`, `reset(opts)`,
  `chooseDir`, `updateSpark`, `chaseTarget`, `die()`, `refreshDerived`, `endlessTile(x, y)` (row y is `rows[-y]`),
  `endlessTick` (endless drone AI, glitch, collisions), and `sim.debug` (test hooks).
- `js/endless.js`: six 27x16 walled templates (S, A-F), `mulberry32`. Markers `H L Z F W` become endless drones.
  Exposed as `window.SparkEndless`. Loaded before the other scripts.
- `js/main.js`: builds `window.SparkRun` (reset, step, getState, debug, endless, view3d). `debug` wraps every
  `sim.debug` key, so new hooks need no main.js edit. Renderer is `SparkRun.view3d` (e.g. `setView('3d')`).
  `updateHud()` fills the header HUD.
- `index.html` header: `#hud-chain`, `#hud-distance` (M16), hidden by default and shown only in endless.
  `[hidden] { display: none !important }` in style.css already overrides `.hud-item`'s flex display.
- `js/render.js` (2D) and `js/view3d.js` (3D) only read state. M16 added endless paths to both (2D
  `viewTop = player.y - 20`, glitch overlay; 3D endless walls, glitch quad, top camera, Spark hidden in first
  person). Classic paths stay as they were. `drawDrone` falls back safely for unknown drone names.

Hook wiring:
- New test hook: add it to `sim.debug` in sim.js. main.js picks it up automatically.
- `setFlags` (`invulnerable`, `freezeDrones`, `freezeGlitch`, ...) updates only the flags given and persists until `reset`.
- Classic `reset()` gives `gameMode: 'classic'`, `endless: null`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- Drone hooks (M15): `spawnDrone(type, tileX, tileY, dir?)` returns the id (null outside endless). `setDrone` takes
  an id in endless and a name in classic. `clearDrones` empties endless drones only.
- M16: `setChain(n)` sits next to `setGlitch`. Sets `s.endless.chain = max(0, floor(n))` and refreshes derived state.
- Guard endless-only behaviour with `gameMode === 'endless'`. Classic must stay unchanged.

Endless state (`s.endless`): `glitchY`, `glitchSpeed`, `freezeGlitch`, `distance`, `bestDistance`, `chain` (M16).
`s.drones` is ordered by id, with ids assigned row-major as chunks generate. Drone AI details are in spec_notes.md.

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

- **Missing debug hook fails whole criteria.** M13 a01 (120/123): `S.debug.clearDrones is not a function` in AC-13.4-6.
  M16 a01 (141/142): `S.debug.setChain is not a function` in AC-16.6, even though its HUD code worked. Before the
  self-check, grep the spec for every `debug.` / `SparkRun.` name and confirm each exists with the exact spelling.
- **Freeze flags stop the whole drone AI, not only movement.** M15 a01 (135/136): a sleeper on Spark's tile woke
  under `freezeDrones` and killed him. Fix: run the wake/move loop in `endlessTick` only when `!s.flags.freezeDrones`.
  Collisions still run (a frozen active drone can kill; a frozen asleep drone is harmless). Targets are still computed.
- **Self-checks can pass while the verifier fails.** M15 a01's 23/23 missed the frozen-sleeper case; M16 a01's
  HUD checks missed the absent hook. Cover every flag in the hook table, combined cases included, and every hook name.
- **Harness mistakes look like code bugs** (M16 a01: 14/20 failed, all harness). Call `setCameraMode` before `reset`
  (after it, no snap happens). After `setPlayer`, `step(1)` at least, because the camera glides at k=0.12 per tick.
  Put test drones on open tiles inside their sight range.
- **Render exceptions are failures.** `view3d.js` looped over a fixed 29 rows of an empty tile array in endless and
  threw. Iterate over the tiles that exist. Render in the new mode, with drones present, in both 2D and 3D, and check page errors.
- **Classic regressions.** Shared helpers and debug hooks must be no-ops in classic. `clearDrones` only acts in endless.
- **Undefined constants.** M15 a01 used `EDRONE_SPEED_FRIGHT`, which did not exist. Run `node --check` and grep new names.
- **Test-setup mistakes that look like code bugs:**
  - A glitch north of Spark (-13.6 vs -2) kills on contact. Place it just south (M14 used -1.9), keep `glitchY - y >= 0.5`.
  - The glitch can kill Spark around tick 240 in long runs. Use `freezeGlitch` when testing drones.
  - A glitch can pass Spark during `step(100)` when a wall blocks him. Re-place Spark about every 100 ticks.
  - A lancer 14 tiles away stays idle (sight range 12). A wall in template S stopped Spark one tile early.
- **Template geometry.** Every endless template is exactly 27x16 with wall borders. Validate after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** It uses `death` with `{cause:'glitch', lives:0}` and the 90-tick
  `dying` then `gameOver` path.

## spec_notes.md
# Spec details that were easy to misread (SDD v1.2, sections 6, 11, 14)

- Endless (section 14) starts with chunks 0-2, `topRow = -47`, chunk 0 = template `S`. Template draws use
  `mulberry32(seed + 1000)`, one per chunk. Generation stops when `topRow <= player.y - 40`.
- Endless start: `lives` 1, `level` 1, `bitsRemaining` -1, `gameMode` 'endless'. Spark starts at (13, -2) facing up.
- Spark moves 7.5 tiles/s (about 1 tile in the first 8 ticks; 7.5 tiles in 60 ticks in an open corridor).
- Glitch (M14, passed 129/129): speed `min(6, 2 + 0.25 * floor(playTicks / 600))` tiles/s, tripled while
  `glitchY - player.y > 20`. Moves only in `playing`. Contact kill when `glitchY - player.y < 0.5`, ignoring invulnerability.
- Speed steps: `playTicks` counts ticks before the current one, so the first 2.25 speed appears on the 601st playing tick.
- Hook contract (section 6): `freezeDrones` means drones neither move nor change state, but targets are still
  computed. `invulnerable` stops active drones from killing Spark.
- Drone AI (M15): hunter speed 6.5, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps beyond 12, and is
  harmless on Spark's tile while frozen. Lancer has a 12-tile sight range and charges along a line. Frightened speed 4.
- Endless views (14.8, M16): 2D canvas shows 29 rows, top = world row `viewTop = player.y - 20`, so Spark sits
  20.5 tiles below the top edge. Tile (c, y) is centred at ((c + 0.5) * ts, (y - viewTop + 0.5) * ts).
- M16 HUD (AC-16.6): `#hud-chain` and `#hud-distance` hidden in classic, visible in endless, driven by `debug.setChain`.
- The spec does not define the 2D look of pickups. M16 used coloured dots and the verifier accepted them.
- Projection (section 11): `depth < 0.05` means no projection. Scatter-to-chase switch is about tick 360 of play (+-1).
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.
- Hook-contract criteria name exact `debug.` / `SparkRun.` identifiers, and they must match the spec exactly.

## workflow.md
# Workflow that worked for milestone work

1. Read the SPEC.md sections for the current milestone, then the current workspace. The workspace persists between
   attempts, so most of a milestone may already exist.
   Costs: M13 a02 23 turns, $0.12 (a01: 48 turns, $0.28). M14 a01 27 turns, $0.036 (129/129).
   M15 a01 41 turns, $0.218 (135/136). M15 a02 12 turns, $0.009 (136/136). M16 a01 23 turns, $0.139 (141/142).
   M16 a02 7 turns, $0.007 (142/142).
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap (missing name,
   crash, wrong value, unhonoured flag). Fix only those first. Targeted fixes passed the verifier in M15 a02 and M16 a02.
3. Before the self-check, grep the spec for every `debug.` / `SparkRun.` name and confirm each exists exactly.
4. Make small, targeted edits with Edit. Keep classic behaviour unchanged. Run `node --check` on each changed JS file.
5. Self-check: one script covering every criterion, every flag in the hook table, and a classic regression pass.
   Drive `index.html` through headless Chromium over file:// (Playwright has worked for M14 to M16), so
   `window.SparkRun` and the render path both run. Soak-test invariants over many ticks.
6. When a check fails, check the spec and the maze first, then the harness setup (see pitfalls.md).
   Test setup: `reset()` starts in `ready`, so pass `phase: 'playing'` to play. Set camera mode before `reset`.
7. Keep scratch scripts in a scratch directory outside the game files. Run one simple shell command at a time;
   compound commands and long heredocs were rejected by the permission check.
8. Final report: list changed files, what your own checks verified, and that the verifier decides acceptance.
   After a targeted fix, re-run the failing criterion and the classic pass if cheap.
