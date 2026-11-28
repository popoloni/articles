You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M18 — Power-ups. Make every acceptance criterion of M18 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16, M17) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M18.

Acceptance criteria of M18 (from SPEC.md section 11):
- **AC-18.1** [power] Loadout default, custom and invalid; pickup types follow `loadout[(j + k) % 3]`; `pickups` lists them.
- **AC-18.2** [power] Collecting activates the power-up for 360 ticks (event `powerup`, announcement); the timer counts only `playing` ticks and ends with `powerEnd`; a further pickup is a big bit (+60 ticks up to 600, +50 score).
- **AC-18.3** [power] Laser: `beam` follows Spark's direction up to 12 tiles and stops at walls; drones in it are destroyed for 100 points.
- **AC-18.4** [power] Freeze quarters drone speeds; bomb turns a deadly contact into an explosion of radius 4 and also explodes when time runs out.
- **AC-18.5** [power] Stealth: no death on contact, hunters wander, lancers are not sighted. Fire: burning trail for 120 ticks destroys drones, contacts destroy drones.
- **AC-18.6** [power] Magnet eats the bits within Manhattan distance 3 every tick.
- **AC-18.7** [render] 3D: pickups are drawn at `(x, 0.3, y)` in their type colours.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_dbfdc72e65b9a219 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (plain JS, no build step)

- `js/sim.js`: sim in one IIFE, no DOM. `W=27, H=29`, `NAMES` (~l.41). `createSim`, `reset(opts)`, `chooseDir`,
  `updateSpark`, `chaseTarget`, `die()`, `refreshDerived`, `emit(type, details)` (~l.71; `s.events` capped at 50), `sim.debug`.
- Endless in sim.js (~l.390-490): `endlessTopRow()`, `generateChunks()`, `endlessTile(x, y)` (row y is `rows[-y]`), `endlessEat`.
  `endlessTick` (~l.849): updateSpark, endlessTileChange, endlessEat, drones (skipped when frozen), collisions, glitch.
- `js/endless.js`: six 27x16 walled templates (S, A-F), `mulberry32`. Markers `H L Z F W` become drones. `window.SparkEndless`. Loaded first.
- `js/main.js`: builds `window.SparkRun` (reset, step, getState, debug, endless, view3d). `debug` wraps every `sim.debug`
  key, so new hooks need no main.js edit. `announce(text)` (~l.60) is the only announcer: it clears, then sets text. `updateHud()`.
- `index.html`: `#hud-chain`, `#hud-distance`, hidden unless endless. The `[hidden]` rule in style.css overrides `.hud-item`.
- `render.js` (2D) and `view3d.js` (3D) only read state. Endless paths exist in both (2D `viewTop = player.y - 20`).
  Classic paths unchanged. `drawDrone` falls back safely for unknown names.

Hooks:
- Sim-to-UI: `onAnnounce` (M17), passed by main.js and routed to `announce()`.
- `setFlags` updates only the flags given and persists until `reset`.
- Classic `reset()`: `gameMode:'classic'`, `endless:null`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- M15: `spawnDrone(type, x, y, dir?)` returns the id (null outside endless). `setDrone` takes an id (endless) or a name
  (classic). `clearDrones` acts in endless only.
- M16: `setChain(n)` sets `s.endless.chain = max(0, floor(n))`. M17: it also raises the best chain. Grep for `bestChain` before use.
- Guard endless-only code with `gameMode === 'endless'`.

Endless state (`s.endless`): `glitchY, glitchSpeed, freezeGlitch, distance, bestDistance, chain, bestChain`.
`s.drones` is ordered by id, assigned row-major as chunks generate. Drone AI: spec_notes.md.

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

Recurring causes: missing names (M13, M16), spec-mandated effects never fired (M17), harness setup (M14, M16).

- **Missing debug hook fails whole criteria.** M13 a01: `S.debug.clearDrones is not a function`. M16 a01: `setChain`
  missing although its HUD worked. Grep the spec for every `debug.` / `SparkRun.` name and confirm exact spelling.
- **Spec-mandated effects can be missing even when state is right.** M17 a01: no `Overflow` announcement was made
  (AC-17.5). Fixed with `onAnnounce` in sim.js, routed by main.js. For each AC naming an announcement or HUD change,
  trace the code that fires it.
- **Freeze flags stop the whole drone AI.** M15 a01: a sleeper on Spark's tile woke under `freezeDrones` and killed him.
  Run the wake/move loop only when `!s.flags.freezeDrones`. Collisions still run; targets are still computed.
- **Self-checks can pass while the verifier fails.** Cover every flag in the hook table, combined cases included, and every hook name.
- **Harness mistakes look like code bugs.** M16 a01: 14/20 failed, all harness. Call `setCameraMode` before `reset`.
  After `setPlayer`, `step(1)` at least (camera glides at k=0.12). Put test drones on open tiles inside sight range.
- **Pick test tiles from the real map.** M17 a01: `pair: null` because template S has no adjacent space tiles near the
  start. Print the template rows first.
- **Test pickups get consumed.** M17 a01: a bit eaten earlier in the script left an empty tile. Use fresh targets per section.
- **Render exceptions are failures.** `view3d.js` looped over a fixed 29 rows of an empty array in endless and threw.
  Iterate over tiles that exist. Render endless with drones in 2D and 3D, and check page errors.
- **Classic regressions.** Shared helpers and debug hooks must be no-ops in classic.
- **Undefined constants.** M15 a01 used `EDRONE_SPEED_FRIGHT`, which did not exist. Run `node --check` and grep new names.
- **Glitch test setup.** A glitch north of Spark (-13.6 vs -2) kills on contact; place it just south (M14: -1.9), keep
  `glitchY - y >= 0.5`. It can kill around tick 240 in long runs, so use `freezeGlitch` when testing drones. Re-place
  Spark about every 100 ticks. A lancer 14 tiles away stays idle (sight 12).
- **Template geometry.** Each endless template is exactly 27x16 with wall borders. Validate after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** It uses `death` with `{cause:'glitch', lives:0}`, then the 90-tick `dying` and `gameOver` path.

## spec_notes.md
# Spec details that were easy to misread (SDD v1.2, sections 6, 11, 14)

- Endless (14): starts with chunks 0-2, `topRow = -47`, chunk 0 = template `S`. Draws use `mulberry32(seed + 1000)`, one per chunk.
  Generation stops when `topRow <= player.y - 40`. Start: `lives` 1, `level` 1, `bitsRemaining` -1, Spark at (13, -2) facing up.
- Spark moves 7.5 tiles/s (7.5 tiles in 60 ticks in an open corridor).
- Glitch (M14, 129/129): speed `min(6, 2 + 0.25 * floor(playTicks / 600))`, tripled while `glitchY - player.y > 20`.
  Moves only in `playing`. Contact kill when `glitchY - player.y < 0.5`, ignoring invulnerability.
- `playTicks` counts ticks before the current one: the first 2.25 speed appears on the 601st playing tick.
- Hook contract (6): `freezeDrones` stops drones moving and changing state, but targets are still computed.
  `invulnerable` stops active drones killing Spark.
- Drone AI (M15): hunter speed 6.5, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps beyond 12, harmless
  on Spark's tile while frozen. Lancer sight 12, charges along a line. Frightened speed 4.
- Endless view (14.8, M16): 2D shows 29 rows, top = `viewTop = player.y - 20`. Tile (c, y) is centred at
  ((c + 0.5) * ts, (y - viewTop + 0.5) * ts).
- M16 HUD (AC-16.6): `#hud-chain` and `#hud-distance` hidden in classic, visible in endless, driven by `debug.setChain`.
- Chain value (M17, 147/147): a bit at chain 1 is worth 10, still 10 at chain 64, and 20 at chain 65. Test both sides of 64/65.
- Overflow (M17, AC-17.5): the event must be announced, not only recorded.
- The spec does not define 2D pickup visuals; coloured dots (M16) were accepted.
- Projection (11): `depth < 0.05` means no projection. Scatter-to-chase switch at about tick 360 of play (+-1).
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.
- Hook-contract criteria name exact `debug.` / `SparkRun.` identifiers. Match the spec spelling.

## workflow.md
# Workflow that worked for milestone work

Costs (turns, USD, verifier): M13 a01 48, $0.28 (120/123); M13 a02 23, $0.12; M14 a01 27, $0.036 (129/129);
M15 a01 41, $0.218 (135/136); M15 a02 12, $0.009 (136/136); M16 a01 23, $0.139 (141/142); M16 a02 7, $0.007 (142/142);
M17 a01 23, $0.030 (147/147).

1. Read the SPEC.md sections for the milestone, then the workspace. The workspace persists, so most of a milestone may
   already exist (M17: most was in sim.js). Map each AC to existing code and look for gaps; don't rewrite.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap (missing name, crash,
   wrong value, unhonoured flag, effect never fired). Fix only those first. Targeted fixes passed in M15 a02, M16 a02, M17 a01.
3. Before the self-check, grep the spec for every `debug.` / `SparkRun.` name and for each announcement or HUD effect,
   and confirm each exists and fires.
4. Small, targeted Edits. Keep classic unchanged. Run `node --check` on each changed JS file.
5. Self-check: one script covering every criterion, every flag in the hook table, and a classic pass. Drive `index.html`
   through headless Chromium over file:// (Playwright, M14 to M17). Print the map before choosing test tiles, use fresh
   pickups per section, and soak-test invariants over many ticks.
6. On a failed check, check the spec and the maze first, then the harness setup (see pitfalls.md). `reset()` starts in
   `ready`, so pass `phase: 'playing'` to play. Set camera mode before `reset`.
7. Keep scratch scripts out of the game files. Compound shell commands, heredocs and pipes after `node` were rejected
   by the permission check. Write the script with Write, then run it as one simple command. If a write is denied, use
   the session scratchpad the environment provides.
8. Final report: list changed files, what your own checks verified, and that the verifier decides acceptance.
