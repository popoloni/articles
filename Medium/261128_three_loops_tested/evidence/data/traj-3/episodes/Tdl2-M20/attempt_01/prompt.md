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

Memory store mem_18030596553659caf (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN)

Workspace: SPEC.md (~74 KB, read in chunks), index.html, css/style.css, js/{sim,main,render,view3d,audio}.js.
No test files; the verifier runs its own suite.

- js/sim.js: pure simulation (no DOM, no wall clock). Read it whole before editing.
  - IIFE, 'use strict'. MAZE, TEMPLATES, PHASES, ENDLESS_OVERLOAD = 360, mulberry32, speedTable.
  - createSim(hooks): the only sim-to-UI channel is hooks onSfx, onPhase, onAnnounce.
  - key(): in the title phase, Enter starts classic; KeyE starts endless (M19: seed 1, default loadout, phase 'ready').
  - Endless section "// ---- endless mode (section 14) ----": startEndless, endlessTileAt, chunk generation,
    drone AI (M15), glitch (M14), chain and overflow (M17), power-ups (M18).
  - Tick order (14.4): movement and collection, drones, contacts, power effects, glitch, generation.
  - reset({mode, seed, phase, loadout}): classic reset sets gameMode 'classic', endless null, clears endless drones.
  - getState(): refreshes derived values and endless speeds and targets first. Anything tests read must be refreshed here.
  - `debug`: test hooks (setDrone, clearDrones, spawnDrone, setGlitch, ...). Confirm a name exists before using it.
- js/main.js: init(); lsGet/lsSet (try/catch); onPhase (game over saves highScore and bestDistance); announce(text) writes
  #announcer. Builds the `SparkRun` test object {reset, step, input, key, getState, endless, debug, view3d, testMode};
  every sim.debug key is wrapped automatically. Persistent keys: sparkrun.highScore, sparkrun.bestDistance.
  - Title overlay shows OVERFLOW with an E hint; endless game over shows GAME OVER, DISTANCE n, SCORE n (M19).
  - HUD #hud-chain and #hud-distance show only in endless games.
- js/render.js: createRenderer(canvas, maze, W, H); classic and endless 2D paths; draws 'P' tiles.
- js/view3d.js: 3D projection and scene. Reads state only. Endless camera, walls, drone colours, glitch quad, pickup sprites.
- index.html: loads scripts; run from file:// with ?test=1. Holds #announcer, #hud-chain, #hud-distance.
- Files touched: M16 render, view3d, main, index.html; M17 sim, main; M18 sim, view3d; M19 sim, main (index.html unchanged).

Test setup: headless Chromium via Playwright. `require('playwright')` from the working dir worked M15–M18; in M19 it
resolved from a global install, so check with require.resolve. A quick Node check: vm.runInNewContext(src, {window: win}),
then win.SparkSim.create({}).

## pitfalls.md
# Pitfalls that failed the verifier or cost attempts

Sim and hook side:
1. Hook names: the verifier calls debug.* names exactly as the SPEC spells them. M13 attempt 1 scored 120/123
   ("clearDrones is not a function"). Grep sim.js and main.js for every name the criteria call. Endless setDrone(id, props);
   classic setDrone(name, ...). `debug.setPlayer` threw a TypeError in M17.
2. Endless drones in getState().drones need id, name, position, dir, state, target, speed. Refresh hunter target and speed there.
3. Classic reset() must clear endless drones and set endless to null.
4. Discarded rows must leave world.grid, not just be hidden, or setGlitch revives them. Glitch-reached drones go via droneLost.
5. A branch that exists is not finished. M17's overflow branch did not destroy or score drones. Read each body against its criterion.
6. UI text cannot come from sim.js. Use onAnnounce, wired to announce() in main.js, and check the text reaches #announcer.
7. A pickup during an active power is a bigBit (+60 ticks capped at 600, +50 score, chain +1), not a new power.
8. highScore differs between classic and endless runs (M15: 0 vs 30). Exclude it after checking the spec.

Test side (every harness failure in M18 and M19 was a test error, not a sim bug):
9. Off-by-one: "playTicks 600" is the state after 600 played ticks.
10. Spawn test drones only in generated rows (y <= -48 or y > 0 cannot move). Use glitchY 6 for normal tests.
11. The glitch moves NORTH: glitchY falls from 6. M19's check wrongly expected a rise.
12. A glitch north of Spark kills it (M16). setGlitch(-1000) discards every row (M17). Use realistic values.
13. Await one requestAnimationFrame after each step before reading pixels. Keep steps inside the window being checked (M17).
14. A sleeping drone on Spark's tile wakes at Manhattan distance <= 6 and kills.
15. Use a fresh game per power test: a bomb during an active freeze became a big bit and killed Spark (M18).
16. Fire trail tiles keep appearing while Spark moves. Check the first tile's expiry, or hold still.
17. Steering failure (M19): Spark stopped at the row -6 wall while heading up. The tiles and start (13,-2) were correct.
    Dump the tiles around Spark before editing sim.js.

Rule: when a check fails, first re-check the expectation against the spec and a state dump. Then edit sim.js.

## spec_details.md
# Spec details that are easy to misread

SPEC.md layout (SDD v1.2): milestone text is in section 11 (M13 ~line 540, M19 ~596). Section 13 is the 3D view.
Section 14 is endless OVERFLOW (M13–M20; 14.2 ~line 705). Criteria are tagged AC-<m>.<n>, some [hook-contract].
7.5 drone rule: at tile centres pick among walkable neighbours, excluding the reverse of the current dir.

Endless rules:
- 14.1: glitch starts at glitchY 6, speed 2, and does not move in ready or paused. It moves north (glitchY falls).
- 14.2: columns 0–26, rows y <= 0, 16-row chunks. Speed 2 until playTicks 600 (then 2.25), 2.25 until 1200 (then 2.5).
  playTicks counts ticks already played.
- Chunks: chunk 0 is 'S'; later chunks pick from the 6-letter template with mulberry32(seed + 1000). Read templates from SPEC.
  Expected: seed 1 -> SAB, 2 -> SCD, 7 -> SFB, 99 -> SDC, 12345 -> SEF.
- 14.4: rows south of the glitch are discarded for good. Drones it reaches are lost (droneLost).
- 14.5: markers H, L, Z, F, W spawn an endless drone when their chunk is generated; they still become bits.
- 14.9: bestDistance is saved like highScore (load at startup, save at game over).
- Classic must keep its behaviour. Check classic-start and classic-after-endless.

As implemented (re-check against the milestone text before reuse):
- M15 drones: Hunter 6.5 t/s, targets Spark's tile. Faller 4 t/s. Sweeper 5 t/s, reverses at walls. Lancer idles until
  Spark is on a clear row or column within 12 tiles, then charges at 10 t/s. Sleeper wakes at Manhattan <= 6.
- M16 presentation: 2D viewTop = player.y - 20; rows south of glitchY are red. 3D endless target (13, 30, pz - 6), fov 50.
- M17 chain/overflow: bit value by chain band 10/20/30/40 (64th bit = 10, 65th = 20). Chain breaks on an empty tile.
  Overflow destroys every endless drone for +100 each, resets chain, announces 'Overflow'.
- M18 power-ups: P tile type = loadout[(j + k) % 3] (check what j is). Default loadout laser, freeze, bomb; invalid falls
  back to default. First pickup sets power = {type, ticksLeft: 360}.
- M19 endless shell (160/160): Enter starts classic, KeyE starts endless. Title shows BEST DISTANCE n when > 0.
  Endless game over shows GAME OVER, DISTANCE n, SCORE n; Enter returns to the title; #announcer shows 'Distance n'.

3D projection: no projection if depth = d·forward < 0.05; otherwise use the SPEC 13 formulas exactly.

## workflow.md
# Workflow that worked

- Read the milestone section and all of sim.js first. Endless scaffolding may exist from earlier milestones. List gaps against each criterion.
- Use Edit for single changes. For scripted patches, assert each anchor matches exactly once before replacing.
- Shell rejected M13–M19: complex heredocs, nested quotes, `$(...)`, brace-plus-quote, `&&`/`||` chains, `cd` in compound
  commands, `sed -i`. Write scripts with the Write tool into the scratchpad, then run `node file.js`.

Self-check order:
1. `node --check` on every changed js file.
2. Node vm harness: reset({mode:'endless', seed, phase, loadout}); check each criterion numerically.
3. Trace drone positions tick by tick (tick, x, y, dir, speed, state).
4. Soak: random input over several endless games. No exceptions, no drones in discarded rows, deterministic, seeds diverge.
5. Headless Playwright on file:// index.html?test=1: hook names exist, no page errors, announcer and HUD text.
6. Call every hook name the criteria use, exactly as written in SPEC, before claiming done.
7. Classic smoke run. Say that no M1–M12 suite exists.
8. Presentation milestones (M16): check HUD per mode, camera, pixel colours, and a classic regression.

Reporting:
- Give exact verifier totals and any failed or skipped checks. Don't call a milestone done until the verifier passes.
  The verifier's verdict is the authority. An executor's own headless run is not the verifier (M19).
- Verifier totals (attempt 1 unless noted): M13 123 (attempt 2; attempt 1 was 120/123), M14 129, M15 136 (~$0.20),
  M16 142 (~$0.17), M17 147 (26 turns, $0.038), M18 154 (34 turns, $0.166), M19 160 (25 turns, 116 s, $0.028).
