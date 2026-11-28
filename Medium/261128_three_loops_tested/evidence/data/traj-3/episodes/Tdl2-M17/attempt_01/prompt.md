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

Memory store mem_761eceb2155c2bd3f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN browser game)

Working dir: SPEC.md (~74 KB, SDD v1.2; read in offset/limit chunks), index.html, css/style.css, js/{sim,main,render,view3d,audio}.js.
No test files or node_modules in the workspace; the verifier runs its own suite.

- js/sim.js: pure simulation (no DOM, no wall-clock). Grows with every milestone; read it whole before editing.
  - IIFE with 'use strict'. Holds MAZE rows, TEMPLATES, PHASES, ENDLESS_OVERLOAD = 360, mulberry32, speedTable(level).
  - createSim(hooks) builds state `s`. Helpers: tileAt, mazeWalkable (chars '.', 'o', ' ', 'P'), neighbourWalkable,
    wrapCol, onCentre, chooseDir (7.5 rule), startOverload/endOverload, updateSpark, die(cause), checkCollisions.
  - Classic drones: 4-entry s.drones loop. Endless drones: list on s.endless, handled in branches gated by gameMode 'endless'.
  - Section "// ---- endless mode (section 14) ----": startEndless(opts), endlessTileAt(x, y), chunk spawn of drones
    (marker H, L, Z, F, W), per-type drone AI and movement (M15), glitch logic (M14: movement, speed schedule,
    glitch-contact death, freeze, setGlitch, row discard, droneLost event).
  - reset({mode, seed, phase, loadout}): classic reset sets gameMode 'classic', endless null, clears endless drones.
  - getState(): reports `drones` for both modes. Anything read by tests (hunter target, speed) must be refreshed here too.
  - `debug` object: test hooks (setDrone, clearDrones, spawnDrone, setGlitch, ...).
- js/main.js: init(); lsGet/lsSet (try/catch); onPhase(phase, prev, s) (gameOver branch saves high score and bestDistance);
  builds the `SparkRun` test object. It wraps every key of sim.debug automatically, so a new debug fn needs no main.js edit.
  Exposes SparkRun.endless.tileAt -> sim.endlessTileAt. Persistent keys: sparkrun.highScore, sparkrun.bestDistance.
  Also owns the HUD: #hud-chain and #hud-distance (in index.html) are shown only in endless games and hidden in classic.
  Passes the endless tile lookup into both renderers.
- js/render.js: createRenderer(canvas, maze, W, H); 2D drawing. Has a classic path and an endless path (added M16).
  Endless 2D view scrolls with viewTop = player.y - 20 and paints the glitch over every pixel south of glitchY.
- js/view3d.js: 3D projection (use SPEC formulas exactly) and scene. Reads state only, never writes it.
  Endless camera, live-row walls, drone colours and the glitch quad are in the endless branch (added M16).
- js/audio.js: small audio module.
- index.html loads the scripts; the game is opened from file:// with ?test=1 for tests.
- Presentation milestones (M16) touched only render.js, view3d.js, main.js, index.html; sim rules were already complete.

Test setup: headless Chromium via Playwright, `require('playwright')` from the working dir (resolved in the M15 and M16 runs).
A quick Node check can load sim.js with vm.runInNewContext(src, {window: win}) and use win.SparkSim.create({}).

## pitfalls.md
# Pitfalls that failed the verifier or cost attempts

1. Missing debug hook = crashed criteria. M13 attempt 1 scored 120/123: AC-13.4/13.5/13.6 crashed with
   "S.debug.clearDrones is not a function". The verifier calls hook names directly.
   - Before finishing, list every `debug.*` / hook name the acceptance criteria call, then grep js/sim.js and js/main.js for each.
   - Run this verifier-style check on the exact names as written in the spec. "Implemented and checked" is not "verifier-ready".
   - Endless setDrone takes an id: debug.setDrone(id, props). Classic setDrone(name, ...) is unchanged.
2. Endless drones must appear in getState().drones with id, name, position, dir, state, target, speed.
   Hunter target and speed must be refreshed in getState, not only inside a tick (M15 self-check caught this).
   Classic output must stay unchanged.
3. A classic reset() must clear leftover endless drones and set endless to null.
4. Scope creep: each milestone's own spec section only. Drone movement and collisions belong to M15.
5. Discarded rows must be removed from world.grid, not only hidden, or a later setGlitch revives them (14.4).
6. Drones the glitch reaches must be removed and reported via droneLost.
7. Off-by-one in test indexes: "playTicks 600" reads the state after 600 playing ticks. Check the index against the
   spec wording before assuming the sim is wrong.
9. Bad test placement: spawnDrone in rows not yet generated (y <= -48 or y > 0) cannot move (M15). Keep test drones
   inside generated rows, and reset the glitch to 6 for normal tests.
10. Glitch placed north of Spark kills Spark (M16). In pixel/visual tests put glitchY between Spark and the bottom of the
    view, and south of Spark, not north. A test that puts it at -70 with Spark at -60 gave a false "red Spark" reading.
11. Pixel and camera samples read before a frame has run are stale (M16). Await one requestAnimationFrame after each step
    before sampling canvas pixels or camera values.
12. Sleeping drone on Spark's tile is not harmless: it wakes at Manhattan distance <= 6 and kills (15.3).
13. Classic-vs-endless equality check: highScore differs (a session best a classic reset does not clear; M15 saw 0 vs 30).
    Exclude highScore from that comparison, after confirming the spec wording.
14. Wall-forced turns make distance-over-N-ticks smaller than speed x time (M15 read 4.5 tiles vs an expected 6.5).
    Trace positions tick by tick before changing code.

## spec_details.md
# Spec details that are easy to misread

- SPEC.md is SDD v1.2. Section 14 is the endless mode OVERFLOW; milestones M13–M20 are in it.
  Milestone text is in section 11 (e.g. "### M14 — The glitch" near line 550, M13 near line 540).
  Section 13 is the 3D view (v1.1). Acceptance criteria are tagged AC-<milestone>.<n>, some with tags such as [hook-contract].
- Section 5.3: walkability. 7.4 targets. 7.5 drone decision rule: at tile centres, pick among walkable neighbours,
  excluding the reverse of the current dir. 7.7 collisions. 8.1 speeds (tiles/s). 8.2 mode schedule. 8.3 overload
  duration (endless uses 360 ticks). 8.4 release thresholds (bitsEaten).
- 14.1: the glitch starts at glitchY 6 with speed 2; it does not move in ready or paused phases.
- 14.2: speed steps with playTicks: 2 until playTicks 600 (then 2.25), 2.25 until 1200 (then 2.5). playTicks counts ticks already played.
- 14.4: rows south of the glitch front are discarded "for good" (not hidden). Drones the glitch reaches are lost (droneLost).
- 14.5: each chunk marker H, L, Z, F, W spawns an endless drone when the chunk is generated. Markers still become bits in tileAt.
- 14.9: bestDistance is persisted like the high score (load at startup, save on game over).
- 14.10: the full endless object defines the state keys listed in workflow.md.
- Chunk generation: chunk 0 is always 'S'; later chunks use the 6-letter template pick from mulberry32(seed + 1000).
  Templates are taken from SPEC.md at build time, not retyped.
- M15 endless drones as implemented (verifier 136/136). Re-check against SPEC section 15 before reuse:
  - Hunter: 6.5 tiles/s, targets Spark's tile, uses the 7.5 rule.
  - Faller: 4 tiles/s, down-first with side steps.
  - Sweeper: 5 tiles/s, reverses at walls.
  - Lancer: idle until Spark is on a clear row/column within 12 tiles, charges at 10 tiles/s, stops at a wall (speed 0).
  - Sleeper: wakes at Manhattan distance <= 6, sleeps again beyond 12.
  - Drones move at tile centres and never enter non-walkable tiles.
- M16 presentation as implemented (verifier 142/142). Re-check against the M16 text before reuse:
  - 2D: viewTop = player.y - 20. Everything south of glitchY is painted red.
  - 3D endless top camera target (13, 30, pz - 6), fov 50. Walls and bits come from live rows within 30 rows of the camera.
  - Drone colours: five types, sleeper drawn darker when asleep. The glitch is a #ef4444 quad.
  - In first-person mode the endless view draws no Spark sprite.
  - HUD: #hud-chain and #hud-distance show only in endless.
- Projection (3D view): depth = d·forward; if depth < 0.05 there is no projection. Otherwise
  screenX = W/2 + f·xc/depth, screenY = H/2 − f·yc/depth, with f = (H/2)/tan(fov/2).
- Classic mode must keep its behaviour. Verify with a classic-start check and a classic-after-endless check (see pitfall 13).

## workflow.md
# Workflow that worked

- Read the spec's milestone section and the current code before editing. Endless scaffolding may already exist from
  earlier milestones (M15: spawn and hook scaffolding existed; drone AI, movement and collisions were missing).
  Read the whole sim.js, then list what is missing against the acceptance criteria.
- Shell: complex heredocs, nested quotes, `$` expansions, brace-plus-quote sequences, `&&`/`||` chains and `cd` in compound
  commands were rejected (M13, M14, M15, M16). `sed -i` was rejected too. Write scripts with the Write tool into the
  scratchpad, then run `node file.js`. Use the Edit tool for single changes; it worked when shell edits failed.
- Patch with a script that asserts each anchor matches exactly once before replacing (`split(a).length === 2`).
  Anchors must not overlap or repeat (an M14 patch wrote nothing because one anchor matched twice). Then `node --check`.
- Self-check order:
  1. `node --check` on every js file changed (sim.js, render.js, view3d.js, main.js).
  2. Node harness: load sim.js with vm, call reset({mode:'endless', seed, phase, loadout}), check each AC numerically.
  3. Trace drone positions tick by tick (tick, x, y, dir, speed, state) to confirm speeds and turns.
  4. Soak: random input over several endless games; check no exceptions, no drones in discarded rows, ids ordered,
     determinism, and different seeds diverge.
  5. Headless Playwright on file:// index.html with ?test=1: hook names exist, no page errors. Wait a rAF before pixel reads.
  6. Classic smoke run, and say in the report that no M1–M12 suite exists.
- Presentation milestones (M16 pattern): check the HUD toggles per mode, the camera snap, the pixel colours of Spark, bits
  and the glitch, plus a classic regression run. This needed no sim.js changes.
- Verifier-style check: call every hook name the criteria use, exactly as written in the spec, before claiming done.
- Expected endless chunks (chunk 0 = 'S'; later chunks use 'ABCDEF'[floor(gen()*6)] with gen = mulberry32(seed + 1000)):
  seed 1 -> SAB, 2 -> SCD, 7 -> SFB, 99 -> SDC, 12345 -> SEF.
- Endless init (M13): gameMode 'endless', lives 1, level 1, bitsRemaining -1, topRow -47, bottomRow 0, glitchY 6.
  Endless keys: chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain, bestChain,
  overflows, loadout, power, pickups, beam, fire, viewTop.
- Final report: list exact verifier results and any failed or skipped checks. Do not say a milestone is done until
  the verifier total has passed. A report that says "pending" before the verifier runs is accurate (M15, M16).
- Milestone history (cumulative verifier total after the attempt):
  - M13: 123/123 on attempt 2 (attempt 1 had 120/123).
  - M14: 129/129 on attempt 1.
  - M15: 136/136 on attempt 1 (about 52 turns, $0.20). Seven new criteria; no regressions reported.
  - M16: 142/142 on attempt 1 (27 turns, $0.165). Six new criteria; presentation-only changes.
