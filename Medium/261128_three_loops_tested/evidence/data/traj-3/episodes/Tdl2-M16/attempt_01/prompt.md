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

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_bdc3039a2073a24e (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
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
- js/render.js: createRenderer(canvas, maze, W, H); 2D tile drawing.
- js/view3d.js: 3D projection (use SPEC formulas exactly).
- js/audio.js: small audio module.
- index.html loads the scripts; the game is opened from file:// with ?test=1 for tests.

Test setup: headless Chromium via Playwright, `require('playwright')` from the working dir (resolved in the M15 run).
A quick Node check can load sim.js with vm.runInNewContext(src, {window: win}) and use win.SparkSim.create({}).

## pitfalls.md
# Pitfalls that failed the verifier or cost attempts

1. Missing debug hook = crashed criteria. M13 attempt 1 scored 120/123: AC-13.4/13.5/13.6 crashed with
   "S.debug.clearDrones is not a function". The verifier calls hook names directly.
   - Before finishing, list every `debug.*` / hook name the acceptance criteria call, then grep js/sim.js and js/main.js for each.
   - Endless setDrone takes an id: debug.setDrone(id, props). Classic setDrone(name, ...) is unchanged.
2. Endless drones must appear in getState().drones with id, name, position, dir, state, target, speed.
   Hunter target and speed must be refreshed in getState, not only inside a tick (M15 self-check caught this).
   Classic output must stay unchanged.
3. A classic reset() must clear leftover endless drones and set endless to null.
4. "Implemented and checked" is not "verifier-ready". M13 attempt 1 claimed done with 3 failures: its checks covered
   new behaviour, not the hook names the verifier calls. Run the verifier-style check on the exact names.
5. Scope creep: drone movement and collisions belong to M15. Keep each milestone to its own spec section.
6. Discarded rows must be removed from world.grid, not only hidden, or a later setGlitch revives them (14.4).
7. Drones the glitch reaches must be removed and reported via droneLost.
8. Off-by-one in test indexes: "playTicks 600" reads the state after 600 playing ticks. Check the index against the
   spec wording before assuming the sim is wrong.
9. bestDistance is not persisted by default: load from localStorage at startup, save on gameOver (14.9).
10. Bad test placement (M15): spawnDrone in rows not yet generated (y <= -48 or y > 0) cannot move. Setting the glitch
    far north removes every drone south of it. Keep test drones inside generated rows and reset the glitch to 6 for normal tests.
11. Sleeping drone on Spark's tile is not harmless: it wakes at Manhattan distance <= 6 and kills (15.3).
12. Classic-vs-endless equality check: highScore differs (a session best a classic reset does not clear; M15 saw 0 vs 30).
    Exclude highScore from that comparison, after confirming the spec wording.
13. Wall-forced turns make distance-over-N-ticks smaller than speed x time (M15 read 4.5 tiles vs an expected 6.5).
    Trace positions tick by tick before changing code.

## spec_details.md
# Spec details that are easy to misread

- SPEC.md is SDD v1.2. Section 14 is the endless mode OVERFLOW; milestones M13–M20 are in it.
  Milestone text is in section 11 (e.g. "### M14 — The glitch" near line 550, M13 near line 540).
  Acceptance criteria are tagged AC-<milestone>.<n>, some with tags such as [hook-contract].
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
- Projection (3D view): depth = d·forward; if depth < 0.05 there is no projection. Otherwise
  screenX = W/2 + f·xc/depth, screenY = H/2 − f·yc/depth, with f = (H/2)/tan(fov/2).
- Classic mode must keep its behaviour. Verify with a classic-start check and a classic-after-endless check (see pitfall 12).

## workflow.md
# Workflow that worked

- Read the spec's milestone section and the current code before editing. Endless scaffolding may already exist from
  earlier milestones (M15: spawn and hook scaffolding existed; drone AI, movement and collisions were missing).
  Read the whole sim.js, then list what is missing against the acceptance criteria.
- Shell: complex heredocs, nested quotes, `$` expansions, `&&`/`||` chains and `cd` in compound commands were rejected
  (M13, M14, M15). `sed -i` was rejected too. Write scripts with the Write tool into the scratchpad, then run
  `node file.js`. Use the Edit tool for single changes; it worked when shell edits failed.
- Patch with a script that asserts each anchor matches exactly once before replacing (`split(a).length === 2`).
  Anchors must not overlap or repeat (an M14 patch wrote nothing because one anchor matched twice). Then `node --check`.
- Self-check order:
  1. `node --check js/sim.js`.
  2. Node harness: load sim.js with vm, call reset({mode:'endless', seed, phase, loadout}), check each AC numerically.
  3. Trace drone positions tick by tick (tick, x, y, dir, speed, state) to confirm speeds and turns.
  4. Soak: random input over several endless games; check no exceptions, no drones in discarded rows, ids ordered,
     determinism, and different seeds diverge.
  5. Headless Playwright on file:// index.html with ?test=1: hook names exist, no page errors.
  6. Classic smoke run, and say in the report that no M1–M12 suite exists.
- Verifier-style check: call every hook name the criteria use, exactly as written in the spec, before claiming done.
- Expected endless chunks (chunk 0 = 'S'; later chunks use 'ABCDEF'[floor(gen()*6)] with gen = mulberry32(seed + 1000)):
  seed 1 -> SAB, 2 -> SCD, 7 -> SFB, 99 -> SDC, 12345 -> SEF.
- Endless init (M13): gameMode 'endless', lives 1, level 1, bitsRemaining -1, topRow -47, bottomRow 0, glitchY 6.
  Endless keys: chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain, bestChain,
  overflows, loadout, power, pickups, beam, fire, viewTop.
- Final report: list exact verifier results and any failed or skipped checks. Do not say a milestone is done until
  the verifier total has passed; an M15 report that said "pending" was accurate.
- Milestone history (cumulative verifier total after the attempt):
  - M13: 123/123 on attempt 2 (attempt 1 had 120/123).
  - M14: 129/129 on attempt 1.
  - M15: 136/136 on attempt 1 (about 52 turns, $0.20). Seven new criteria; no regressions reported.
