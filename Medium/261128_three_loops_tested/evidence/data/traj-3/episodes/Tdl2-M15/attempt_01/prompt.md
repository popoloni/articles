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

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_87d01b5f0cf6b682f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN browser game)

Working dir holds SPEC.md (~74 KB; read it in offset/limit chunks or with allow_large), index.html, css/style.css, js/*.js.

- js/sim.js (~970 lines after M13, larger after M14): pure simulation, no DOM, no wall-clock.
  - Wrapped in an IIFE with 'use strict'. Holds MAZE (string rows), ENDLESS_OVERLOAD = 360, mulberry32 PRNG.
  - reset({mode, seed, phase, loadout}) sets state. Classic reset: gameMode 'classic', endless null, endless drones cleared.
  - endlessTileAt(x, y) is the tile lookup for endless chunks.
  - Glitch logic (M14) lives in sim.js: glitch movement, speed schedule, glitch-contact death, freeze, setGlitch.
    Rows south of the glitch front are deleted from the world grid; drones the glitch reaches emit a `droneLost` event.
  - getState() reports state for tests and the renderer; `drones` lists entries.
  - `debug` object holds test hooks (setDrone, clearDrones, spawnDrone, ...).
- js/main.js: init(); localStorage helpers lsGet/lsSet (wrapped in try/catch).
  - onPhase(phase, prev, s) switches on phase; the 'gameOver' branch saves high score (and bestDistance, M14).
  - Persistent keys: `sparkrun.highScore`, `sparkrun.bestDistance`. Load at startup, save on gameOver.
  - Builds the `SparkRun` test hook object. Wraps every key of sim.debug, so a new sim.debug function is exposed automatically.
  - Exposes SparkRun.endless.tileAt -> sim.endlessTileAt.
  - Input: swipe/pointer handlers on el.canvas and el.view3d; d-pad buttons.
- js/render.js: createRenderer(canvas, maze, W, H); 2D tile drawing.
- js/view3d.js: 3D projection. Use the SPEC projection formulas exactly (depth < 0.05 means no projection; f = (H/2)/tan(fov/2)).
- js/audio.js: small audio module.
- index.html loads the scripts; the page is opened from file:// with ?test=1 for tests.

Test setup: headless Chromium via Playwright (`require('playwright')`) against file:// index.html. No test files exist in the workspace; the verifier runs its own suite.

## pitfalls.md
# Pitfalls that failed the verifier or cost attempts

1. Missing debug hook = crashed criteria. M13 attempt 1 scored 120/123: AC-13.4, 13.5, 13.6 crashed with
   "S.debug.clearDrones is not a function". The verifier calls hook names directly. Attempt 2 fixed it (123/123).
   - Before finishing, list every `debug.*` / hook name the acceptance criteria call (section 11 and the milestone text),
     then grep js/sim.js and js/main.js for each one.
   - Endless setDrone takes an id: debug.setDrone(id, props). Classic setDrone(name, ...) is unchanged.
2. Endless drones must appear in getState().drones (id, name, position, dir, state, target, speed).
   Classic output must stay unchanged.
3. A classic reset() must clear leftover endless drones and set endless to null.
4. M13 attempt 1 claimed "implemented and checked" while the verifier still had 3 failures. Its own checks covered the
   new behaviour, not the hook names the verifier calls. Run the verifier-style check on the exact hook names.
5. Scope creep: drone movement and collisions belong to M15. Keep each milestone to its own section of the spec.
6. Discarded rows must be removed from world.grid, not only hidden. Otherwise a later setGlitch can make them live again (14.4).
7. Drones lost to the glitch must be removed and reported (droneLost). A drone-lost check should accept any
8. Off-by-one in test indexes: a check labelled "playTicks 600" must read the state after 600 playing ticks,
   i.e. seen[600] when seen[t] is recorded after the t-th step. Verify the index against the spec wording before
   assuming the sim is wrong.
9. bestDistance is not persisted by default. It must be loaded from localStorage at startup and saved on gameOver (14.9).

## spec_details.md
# Spec details that are easy to misread

- SPEC.md is SDD v1.2. Section 14 is the endless mode OVERFLOW; milestones M13–M20 are in it.
  Milestone text is in section 11 (e.g. "### M14 — The glitch" near line 550); the acceptance criteria are tagged AC-<milestone>.<n>.
- 14.1: the glitch starts at glitchY 6 with speed 2; it does not move in ready or paused phases.
- 14.2: speed steps with playTicks: 2 until playTicks 600 (then 2.25), 2.25 until 1200 (then 2.5). playTicks counts ticks already played.
- 14.4: rows south of the glitch front are discarded "for good" (not hidden). Drones the glitch reaches are lost (droneLost).
- 14.5: each chunk marker H, L, Z, F, W spawns an endless drone when the chunk is generated. Markers still become bits in tileAt.
- 14.9: bestDistance is persisted like the high score (load at startup, save on game over).
- 14.10: the full endless object defines the state keys listed in workflow.md.
- Chunk generation: chunk 0 is always 'S'; later chunks use the 6-letter template pick from mulberry32(seed + 1000).
  Templates are taken from SPEC.md at build time, not retyped, to avoid mistyping.
- Projection (3D view): depth = d·forward; if depth < 0.05 there is no projection. Otherwise
  screenX = W/2 + f·xc/depth, screenY = H/2 − f·yc/depth, with f = (H/2)/tan(fov/2).
- Classic mode must keep its behaviour. Verify with a classic-start check and a classic-after-endless equality check.

## workflow.md
# Workflow that worked

- Read the spec's milestone section and the current code before editing. Endless code may already exist in sim.js
  from earlier milestones: read the whole file first, then list what is missing against the acceptance criteria.
- Shell quoting: complex heredocs, nested quotes, `$` expansions, `&&`/`||` chains and `cd` in compound commands
  were rejected or needed approval (M13 and M14). `sed -i` was also rejected. Write scripts with the Write tool
  into the scratchpad, then run them with a plain `node file.js`. Keep commands simple.
  Use the Edit tool for single changes (it worked when shell edits failed).
- Patch files with a script that asserts each anchor string matches exactly once before replacing
  (M13 attempt 1: 22 replacements, then `node --check`). Don't reuse anchors that overlap with other anchors:
  a scripted replace failed in M14 because one anchor matched twice, and nothing was written.
- Self-check order: `node --check` on changed JS, then a Node check of pure sim logic that loads js/sim.js directly,
  then a headless Playwright run against index.html with ?test=1 (`require('playwright')` works from the working dir).
  Verify seeds against an independent mulberry32.
- Verifier-style check: call every hook name the criteria use, exactly as written in the spec, before claiming done.
- Expected endless chunks (first 3 chunks, chunk 0 = 'S', later chunks use 'ABCDEF'[floor(gen()*6)] with gen = mulberry32(seed + 1000)):
  seed 1 -> SAB, 2 -> SCD, 7 -> SFB, 99 -> SDC, 12345 -> SEF.
- Endless init values (M13): gameMode 'endless', lives 1, level 1, bitsRemaining -1, topRow -47, bottomRow 0, glitchY 6.
  Endless object keys include chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain, bestChain, overflows, loadout, power, pickups, beam, fire, viewTop.
- Check the classic regression path too (classic start, and classic equal after an endless run). No M1–M12 suite exists
  in the workspace, so smoke-test classic mode and say so in the report.
- Final report should list exact verifier results and any failed or skipped checks. Don't claim a milestone is done
  until the verifier total has passed.
- Milestone history: M13 reached 123/123 on attempt 2. M14 passed the verifier with 129/129 on attempt 1
  (cumulative total after the attempt).
