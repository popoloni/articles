You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M20 — Endless integration. Make every acceptance criterion of M20 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16, M17, M18, M19) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M20.

Acceptance criteria of M20 (from SPEC.md section 11):
- **AC-20.1** [quality] 20,000 ticks of an endless game with random input (invulnerable, power-ups collected along the way) keep the invariants: Spark and drones on walkable live tiles, `topRow ≤ player.y − 40`, discarded rows `null`, score never decreasing, no errors.
- **AC-20.2** [timing] Determinism of the endless game including power-ups, chains and the 3D camera.
- **AC-20.3** [quality] Endless `step(3600)` under 1.5 s; 3D `render()` in the endless game under 60 ms on average.
- **AC-20.4** [quality] A classic game after several endless games behaves exactly like a classic game in a fresh page (same states for the same seed and inputs).
- **AC-20.5** [quality] The static rules of AC-12.5 still hold.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_caffb0de9d155c80 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (plain JS, no build step)

- `js/sim.js`: sim in one IIFE, no DOM. `W=27, H=29`, `NAMES` (~l.41), `EDRONE_SPEED` (~l.45), `CHAIN` (~l.58).
  `reset(opts)`, `chooseDir`, `updateSpark`, `chaseTarget`, `die()` (~l.765), `refreshDerived` (~l.335),
  `emit(type, details)` (`s.events` capped at 50), `sim.debug`. Title-phase key handling and `startEndless()` (M19) are here.
- Endless in sim.js (~l.390-500): `endOverload`, `generateChunks()` (types each `P` in row-major order),
  `endlessTile(x, y)` (row y is `rows[-y]`), `endlessEat`. Power-ups: `collectPower(type)` (~l.468), `powerEffects()`
  (~l.535), `powerCountdown()` (~l.553), `endPower`, `bombExplode`.
- `endlessTick` (~l.987 in the M19 run): updateSpark, endlessTileChange, endlessEat, drones (skipped when frozen),
  collisions, glitch; calls `powerEffects`, `powerCountdown`. `updateDistance` (~l.1034).
- `js/endless.js`: six 27x16 walled templates (S, A-F), `mulberry32`. Markers `H L Z F W` become drones; `P` is a
  pickup. Loaded first.
- `js/main.js` (page shell): builds `window.SparkRun` (reset, step, getState, debug, endless, view3d). `TEST_MODE` comes
  from `?test=1`. `debug` wraps every `sim.debug` key, so new hooks need no main.js edit. `announce(text)` (~l.60) is the
  only announcer. Title/overlay HTML is built here (~l.89-96). Best-distance persistence (`localStorage`
  `sparkrun.bestDistance`, M19) and the 3D camera setup are here too.
- `render.js` (2D) and `view3d.js` (3D) read `sim.s`, NOT the `getState()` snapshot. Anything they draw must be a field
  on `s.endless` set in `refreshDerived`. `render.js` `PICKUP` colours (~l.7): laser, freeze, bomb, stealth, fire, magnet.
- `index.html`: `#hud-chain`, `#hud-distance`, hidden unless endless (`[hidden]` in style.css overrides `.hud-item`).

Hooks:
- `onAnnounce` (M17) is routed to `announce()`. `setFlags` updates only the flags given, until `reset`.
- Classic `reset()`: `gameMode:'classic'`, 4 drones. Endless: `reset({ mode: 'endless' })`.
- M15: `spawnDrone` returns the id (null outside endless); `setDrone` takes an id (endless) or name (classic).
  `clearDrones` acts in endless only. M16: `setChain(n)` sets `s.endless.chain = max(0, floor(n))`; M17 also raises
  the best chain. M18: `debug.givePower(type)` goes through `collectPower`, like a real pickup.
- M19: the title-phase `KeyE` handler calls `startEndless()` (seed 1, default loadout, phase `ready`). Enter/Space stay classic.
- Guard endless-only code with `gameMode === 'endless'`.

Endless state (`s.endless`): `glitchY, glitchSpeed, freezeGlitch, distance, bestDistance, chain, bestChain, overflows,
nextId, loadout, power, ptypes, fire`, plus M18 `pickups` and `beam` (set in `refreshDerived` for the renderers).
`s.drones` is ordered by id, row-major as chunks generate.

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

- **Renderers read `sim.s`, not the snapshot (M18).** A field drawn by render.js or view3d.js must be on `s.endless`,
  set in `refreshDerived`. In `getState()` only, it draws nothing.
- **Missing names fail whole criteria.** M13: `S.debug.clearDrones is not a function`. M16: `setChain` missing although
  its HUD worked. Grep the spec for every `debug.` / `SparkRun.` name and check exact spelling.
- **Spec effects can be missing even when state is right.** M17: no `Overflow` announcement (AC-17.5). For each AC
  naming an announcement or HUD change, trace the code that fires it.
- **Freeze flags stop the whole drone AI.** M15: a sleeper woke under `freezeDrones` and killed Spark. Run wake/move
  only when `!s.flags.freezeDrones`. Collisions still run; targets are still computed.
- **Shared end handlers double-fire effects (M18).** The bomb branch called `bombExplode` and `endPower`, which also
  exploded. When adding a branch effect, check the shared end handler.
- **Self-checks can pass while the verifier fails.** Cover every flag in the hook table, combined cases included.
- **Harness mistakes look like code bugs.** M16: 14/20 failed, all harness. Call `setCameraMode` before `reset`;
  `step(1)` after `setPlayer`. Put test drones on open tiles in sight range. M18: a soak died with the glitch unfrozen;
  a beam test used an open corridor; a stealth test read the hunter before it moved.
- **Exact-tick counters.** `ticksLeft === 359` may never occur under random input. Count events instead.
- **Pick test tiles from the real map.** M17: `pair: null` because template S has no free neighbours near the start.
  Print template rows and generate enough chunks first. Use fresh pickups per section.
- **Render exceptions are failures.** `view3d.js` looped over 29 fixed rows of an empty endless array and threw.
  Render endless with drones and pickups in 2D and 3D.
- **Classic regressions.** Shared helpers and debug hooks must be no-ops in classic.
- **Undefined constants.** M15 used `EDRONE_SPEED_FRIGHT`, which did not exist. Run `node --check` and grep new names.
- **Glitch setup.** A glitch north of Spark (-13.6 vs -2) kills on contact; place it just south (-1.9), keep
  `glitchY - y >= 0.5`, use `freezeGlitch` for drone tests, and re-place Spark about every 100 ticks.
- **Template geometry.** Each endless template is exactly 27x16 with wall borders. Validate after editing `endless.js`.
- **Glitch kill bypasses invulnerability.** `death` with `{cause:'glitch', lives:0}`, then the 90-tick `dying` path.
- **Paused still ticks (M19).** `tick` keeps counting while paused. Assert that Spark, the glitch and the phase hold still.

## spec_notes.md
# Spec details that were easy to misread (SDD v1.2, sections 6, 11, 13.6, 14; M14-M19)

- Endless (14): starts with chunks 0-2, `topRow = -47`, chunk 0 = template `S`. Draws use `mulberry32(seed + 1000)`, one per
  chunk. Generation stops when `topRow <= player.y - 40`. Start: `lives` 1, `level` 1, `bitsRemaining` -1, Spark at (13, -2) facing up.
  AC-13.1 lists every field of 14.10 with its initial value.
- Spark moves 7.5 tiles/s. Glitch (M14): speed `min(6, 2 + 0.25 * floor(playTicks / 600))`, tripled while
  `glitchY - player.y > 20`. Moves only in `playing`. Contact kill when `glitchY - player.y < 0.5`, ignoring invulnerability.
  `playTicks` counts ticks before the current one.
- Hook contract (6): `freezeDrones` stops drones moving and changing state, but targets are still computed.
  `invulnerable` stops active drones killing Spark. Hook criteria name exact `debug.` / `SparkRun.` identifiers.
- Drone AI (M15): hunter speed 6.5, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps beyond 12, harmless
  on Spark's tile while frozen. Lancer sight 12, charges along a line. Frightened speed 4.
- Endless view (14.8): 2D top = `viewTop = player.y - 20`, 29 rows. Tile (c, y) is centred at
  ((c + 0.5) * ts, (y - viewTop + 0.5) * ts). 2D pickup visuals are undefined; coloured dots were accepted.
- Automatic drawing (13.6): with view `3d` the scene is drawn every frame and after every `step()`; with view `2d`
  nothing is drawn into `#view3d`.
- M16 HUD (AC-16.6): `#hud-chain` and `#hud-distance` hidden in classic, visible in endless, driven by `debug.setChain`.
- Chain value (M17): a bit at chain 1 is worth 10, still 10 at chain 64, and 20 at chain 65. Test both sides.
- Overflow (M17, AC-17.5): the event must be announced, not only recorded.
- Projection (11): `depth < 0.05` means no projection. Scatter-to-chase switch at about tick 360 of play (+-1).
- N1: no uncaught exceptions. N2: `step(3600)` must finish in under 1.5 s.

M18 power-ups (AC-18.1 to 18.7):
- Loadout default `["laser","freeze","bomb"]`; check the spec for the fallback on invalid loadouts.
- Type of each `P` = `loadout[(j + k) % 3]`, in generation (row-major) order. `pickups` lists uncollected pickups on live rows.
- First pickup: power active for 360 `playing` ticks; emits `powerup` and announces the capitalised name. Timer end emits `powerEnd`.
- Pickup while active = big bit: +60 ticks (cap 600), +50 score, chain +1, event `bigBit`.
- Laser: beam follows Spark's direction; a zap scores 100. Magnet: eats bits within distance 3.
- Freeze: drone speed x0.25 in movement and in reported `speed`.

M19 endless shell (AC-19.1 onward; spec about line 596):
- AC-19.1: `KeyE` on the title starts endless; the title shows `OVERFLOW` with a hint about pressing E.
- AC-19.3: no `BEST DISTANCE` line on a fresh title; it appears once the best is above 0.
- Pause (spec about line 187): a paused game changes nothing except `tick`. Glitch, Spark and phase must hold still.

## workflow.md
# Workflow that worked for milestone work

Results: M14 129/129; M15 a02 136/136; M16 a02 142/142; M17 a01 147/147; M18 a01 154/154 (47 turns, $0.206);
M19 a01 160/160 (30 turns, $0.033). Costlier runs (M13 a01, M15 a01, M16 a01) started from harness or missing-name bugs.

1. Read the SPEC.md sections for the milestone, then the workspace. Most of a milestone may already exist (M17, M18).
   Map each AC to code and look for gaps; don't rewrite. Shell milestones (M19) live mostly in main.js (title text,
   persistence, camera snap) plus one sim.js entry hook.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap (missing name, crash,
   wrong value, unhonoured flag, effect never fired). Fix only those first.
3. Before the self-check, grep the spec for every `debug.` / `SparkRun.` name and each announcement or HUD effect; confirm
   each exists and fires. For anything drawn, confirm the renderer's input object carries it.
4. Small, targeted Edits. Keep classic unchanged. Run `node --check` on each changed JS file.
5. Self-check: one script covering every criterion, every hook-table flag, and a classic pass. Drive `index.html` in
   headless Chromium over file:// (Playwright). Print the map first, use fresh pickups per section, count events rather
   than exact ticks, and soak-test with the glitch frozen.
6. On a failed check, check the spec and the maze first, then the harness (see pitfalls.md). `reset()` starts in
   `ready`, so pass `phase: 'playing'`. Set camera mode before `reset`.
7. Keep scratch scripts out of the game files. Compound shell commands, heredocs, pipes after `node`, and commands
   containing shell variables were rejected or errored. Write the script with Write, then run it as one simple command;
   run `node --check` as separate simple calls.
8. Final report: changed files, what your own checks verified, and that the verifier decides acceptance.
