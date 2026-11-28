You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M19 — Endless shell. Make every acceptance criterion of M19 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16, M17, M18) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M19.

Acceptance criteria of M19 (from SPEC.md section 11):
- **AC-19.1** [input] The title overlay shows `OVERFLOW`; `KeyE` starts an endless game from the title, `Enter` still starts the classic game.
- **AC-19.2** [dom] The endless game-over overlay shows `GAME OVER`, `DISTANCE n` and `SCORE n`; `Enter` returns to the title.
- **AC-19.3** [persistence] `bestDistance` is saved under `sparkrun.bestDistance`, restored after a reload, shown on the title as `BEST DISTANCE n`, and invalid stored values are ignored.
- **AC-19.4** [a11y] `#announcer` says `Distance n` when an endless game ends.
- **AC-19.5** [dom] Real-time endless play from `file://`, in 2D and 3D: `KeyE` starts, Spark goes north with the arrow keys, the glitch advances, no errors.
- **AC-19.6** [input] Pause freezes the endless game (glitch included); the d-pad and swipes steer Spark in the endless game.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_19d269b6a8917757 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (plain JS, no build step)

- `js/sim.js`: sim in one IIFE, no DOM. `W=27, H=29`, `NAMES` (~l.41), `EDRONE_SPEED` (~l.45), `CHAIN` (~l.58).
  `reset(opts)`, `chooseDir`, `updateSpark`, `chaseTarget`, `die()`, `refreshDerived`, `emit(type, details)`
  (`s.events` capped at 50), `sim.debug`.
- Endless in sim.js (~l.390-500): `generateChunks()` (M18: types each `P` in row-major order), `endlessTile(x, y)`
  (row y is `rows[-y]`), `endlessEat` (bits, cores, pickups). Power-ups (M18): `livePickups`, `collectPower(type)`
  (~l.468), `powerEffects()` (~l.535), `powerCountdown()` (~l.553), `endPower`, `bombExplode`.
- `endlessTick` (~l.849-1010): updateSpark, endlessTileChange, endlessEat, drones (skipped when frozen), collisions,
  glitch; calls `powerEffects` and `powerCountdown` (~l.1000).
- `js/endless.js`: six 27x16 walled templates (S, A-F), `mulberry32`. Markers `H L Z F W` become drones; `P` is a
  pickup. Loaded first.
- `js/main.js`: builds `window.SparkRun` (reset, step, getState, debug, endless, view3d). `debug` wraps every `sim.debug`
  key, so new hooks need no main.js edit. `var s = sim.s` (~l.62). `announce(text)` (~l.60) is the only announcer.
- `render.js` (2D) and `view3d.js` (3D) read `sim.s`, NOT the `getState()` snapshot. Anything they draw must be a field
  on `s.endless` set in `refreshDerived`. `render.js` `PICKUP` colours (~l.7): laser, freeze, bomb, stealth, fire, magnet.
- `index.html`: `#hud-chain`, `#hud-distance`, hidden unless endless (`[hidden]` in style.css overrides `.hud-item`).
  Classic paths are unchanged; `drawDrone` falls back safely for unknown names.

Hooks:
- `onAnnounce` (M17) is passed by main.js and routed to `announce()`. `setFlags` updates only the flags given, until `reset`.
- Classic `reset()`: `gameMode:'classic'`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- M15: `spawnDrone` returns the id (null outside endless); `setDrone` takes an id (endless) or name (classic).
  `clearDrones` acts in endless only. M16: `setChain(n)` sets `s.endless.chain = max(0, floor(n))`; M17 also
  raises the best chain. M18: `debug.givePower(type)` goes through `collectPower`, like a real pickup.
- Guard endless-only code with `gameMode === 'endless'`.

Endless state (`s.endless`): `glitchY, glitchSpeed, freezeGlitch, distance, bestDistance, chain, bestChain, ptypes, fire`,
plus M18 `pickups` and `beam` (set in `refreshDerived` for the renderers). `s.drones` is ordered by id, row-major as
chunks generate.

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

- **Renderers read `sim.s`, not the snapshot (M18).** A field drawn by render.js or view3d.js must be on `s.endless`,
  set in `refreshDerived`. In `getState()` only, it draws nothing. M18 caught this by tracing the code path.
- **Missing names fail whole criteria.** M13: `S.debug.clearDrones is not a function`. M16: `setChain` missing although
  its HUD worked. Grep the spec for every `debug.` / `SparkRun.` name and check exact spelling.
- **Spec effects can be missing even when state is right.** M17: no `Overflow` announcement (AC-17.5). For each AC
  naming an announcement or HUD change, trace the code that fires it.
- **Freeze flags stop the whole drone AI.** M15: a sleeper on Spark's tile woke under `freezeDrones` and killed him.
  Run wake/move only when `!s.flags.freezeDrones`. Collisions still run; targets are still computed.
- **Shared end handlers double-fire effects (M18).** The bomb branch called `bombExplode` and `endPower`, which also
  exploded. When adding a branch effect, check the shared end handler.
- **Self-checks can pass while the verifier fails.** Cover every flag in the hook table, combined cases included.
- **Harness mistakes look like code bugs.** M16: 14/20 failed, all harness. Call `setCameraMode` before `reset`;
  `step(1)` after `setPlayer`. Put test drones on open tiles in sight range.
- **Harness mistakes, M18.** A soak died at tick 255 with the glitch unfrozen. A beam-into-wall test used an open
  corridor. A stealth test read the hunter before it moved. A zap score included an eaten bit. A check expected three
  pickups, but chunks S, A, B hold two.
- **Exact-tick soak counters.** `ticksLeft === 359` may never occur under random input. Count events instead.
- **Pick test tiles from the real map.** M17: `pair: null` because template S has no free neighbours near the start.
  Print template rows and generate enough chunks first. Use fresh pickups per section; eaten ones leave empty tiles.
- **Render exceptions are failures.** `view3d.js` looped over 29 fixed rows of an empty endless array and threw.
  Iterate over tiles that exist; render endless with drones and pickups in 2D and 3D.
- **Classic regressions.** Shared helpers and debug hooks must be no-ops in classic.
- **Undefined constants.** M15 used `EDRONE_SPEED_FRIGHT`, which did not exist. Run `node --check` and grep new names.
- **Glitch setup.** A glitch north of Spark (-13.6 vs -2) kills on contact; place it just south (-1.9), keep
  `glitchY - y >= 0.5`, use `freezeGlitch` for drone tests, and re-place Spark about every 100 ticks.
- **Template geometry.** Each endless template is exactly 27x16 with wall borders. Validate after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** `death` with `{cause:'glitch', lives:0}`, then the 90-tick `dying` path.

## spec_notes.md
# Spec details that were easy to misread (SDD v1.2, sections 6, 11, 14; M18)

- Endless (14): starts with chunks 0-2, `topRow = -47`, chunk 0 = template `S`. Draws use `mulberry32(seed + 1000)`, one per
  chunk. Generation stops when `topRow <= player.y - 40`. Start: `lives` 1, `level` 1, `bitsRemaining` -1, Spark at (13, -2) facing up.
- Spark moves 7.5 tiles/s. Glitch (M14): speed `min(6, 2 + 0.25 * floor(playTicks / 600))`, tripled while
  `glitchY - player.y > 20`. Moves only in `playing`. Contact kill when `glitchY - player.y < 0.5`, ignoring invulnerability.
  `playTicks` counts ticks before the current one.
- Hook contract (6): `freezeDrones` stops drones moving and changing state, but targets are still computed.
  `invulnerable` stops active drones killing Spark. Hook criteria name exact `debug.` / `SparkRun.` identifiers.
- Drone AI (M15): hunter speed 6.5, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps beyond 12, harmless
  on Spark's tile while frozen. Lancer sight 12, charges along a line. Frightened speed 4.
- Endless view (14.8): 2D top = `viewTop = player.y - 20`, 29 rows. Tile (c, y) is centred at
  ((c + 0.5) * ts, (y - viewTop + 0.5) * ts). 2D pickup visuals are undefined; coloured dots were accepted.
- M16 HUD (AC-16.6): `#hud-chain` and `#hud-distance` hidden in classic, visible in endless, driven by `debug.setChain`.
- Chain value (M17): a bit at chain 1 is worth 10, still 10 at chain 64, and 20 at chain 65. Test both sides.
- Overflow (M17, AC-17.5): the event must be announced, not only recorded.
- Projection (11): `depth < 0.05` means no projection. Scatter-to-chase switch at about tick 360 of play (+-1).
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.

M18 power-ups (AC-18.1 to 18.7):
- Loadout default `["laser","freeze","bomb"]`. Check the spec for the fallback on invalid loadouts (duplicates, short
  lists, unknown names).
- Type of each `P` = `loadout[(j + k) % 3]`, in generation (row-major) order. `pickups` lists uncollected pickups on live rows.
- First pickup: power active for 360 `playing` ticks; emits `powerup` and announces the capitalised name. Timer end emits `powerEnd`.
- Pickup while active = big bit: +60 ticks (cap 600), +50 score, chain +1, event `bigBit`.
- Laser: beam follows Spark's direction; a zap scores 100. Magnet: eats bits within distance 3.
- Freeze: drone speed x0.25 in movement and in reported `speed`.
- Stealth, fire and bomb each change the contact rule for an active drone touching Spark.

## workflow.md
# Workflow that worked for milestone work

Results: M14 129/129; M15 a02 136/136; M16 a02 142/142; M17 a01 147/147; M18 a01 154/154 (one attempt, 47 turns,
$0.206). Costlier runs (M13 a01, M15 a01, M16 a01) started from verifier failures that were harness or missing-name bugs.

1. Read the SPEC.md sections for the milestone, then the workspace. Most of a milestone may already exist (M17 and M18:
   the scaffolding was in place and the logic was missing in sim.js). Map each AC to code and look for gaps; don't rewrite.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap (missing name, crash,
   wrong value, unhonoured flag, effect never fired). Fix only those first.
3. Before the self-check, grep the spec for every `debug.` / `SparkRun.` name and each announcement or HUD effect, and
   confirm each exists and fires. For anything drawn, confirm the renderer's input object carries it.
4. Small, targeted Edits. Keep classic unchanged. Run `node --check` on each changed JS file.
5. Self-check: one script covering every criterion, every hook-table flag, and a classic pass. Drive `index.html` in
   headless Chromium over file:// (Playwright, M14 to M18). Print the map first, use fresh pickups per section,
   count events rather than exact ticks, and soak-test with the glitch frozen.
6. On a failed check, check the spec and the maze first, then the harness (see pitfalls.md). `reset()` starts in
   `ready`, so pass `phase: 'playing'`. Set camera mode before `reset`.
7. Keep scratch scripts out of the game files. Compound shell commands, heredocs and pipes after `node` were rejected
   by the permission check. Write the script with Write, then run it as one simple command.
8. Final report: changed files, what your own checks verified, and that the verifier decides acceptance.
