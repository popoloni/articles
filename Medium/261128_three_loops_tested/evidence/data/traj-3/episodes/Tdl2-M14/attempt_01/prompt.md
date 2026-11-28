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

Memory store mem_b332910fc301bb48f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN browser game)

Working dir holds SPEC.md (~74 KB; read it in offset/limit chunks or with allow_large), index.html, css/style.css, js/*.js.

- js/sim.js (~800 lines before M13, ~970 after): pure simulation, no DOM, no wall-clock.
  - Wrapped in an IIFE with 'use strict'. Holds MAZE (string rows), ENDLESS_OVERLOAD = 360, mulberry32 PRNG.
  - reset({mode, seed, phase, loadout}) sets state. Classic reset: gameMode 'classic', endless null.
  - endlessTileAt(x, y) is the tile lookup for endless chunks.
  - getState() reports state for tests and the renderer; `drones` lists entries.
  - `debug` object holds test hooks (setDrone, clearDrones, spawnDrone, ...).
- js/main.js: init(); localStorage helpers lsGet/lsSet (wrapped in try/catch).
  - Builds the `SparkRun` test hook object. Wraps every key of sim.debug, so a new sim.debug function is exposed automatically.
  - Exposes SparkRun.endless.tileAt -> sim.endlessTileAt.
  - Input: swipe/pointer handlers on el.canvas and el.view3d; d-pad buttons.
- js/render.js: createRenderer(canvas, maze, W, H); 2D tile drawing.
- js/view3d.js: 3D projection. Use the SPEC projection formulas exactly (depth < 0.05 means no projection; f = (H/2)/tan(fov/2)).
- js/audio.js: small audio module.
- index.html loads the scripts; the page is opened from file:// with ?test=1 for tests.

Test setup: headless Chromium via Playwright (`require('playwright')`) against file:// index.html. No test files exist in the workspace; the verifier runs its own suite.

## pitfalls.md
# Pitfalls that failed the verifier

1. Missing debug hook = crashed criteria. Attempt 1 scored 120/123: AC-13.4, 13.5, 13.6 crashed with
   "S.debug.clearDrones is not a function". The verifier calls hook names directly. Attempt 2 fixed it and scored 123/123.
   - Before finishing, list every `debug.*` / hook name the acceptance criteria call (section 11 and the milestone text),
     then grep js/sim.js and js/main.js for each one.
     debug.setDrone(id, props) (id-based for endless; classic setDrone(name, ...) is unchanged).
2. Endless drones must appear in getState().drones (id, name, position, dir, state, target, speed).
   Classic output must stay unchanged.
3. A classic reset() must clear leftover endless drones and set endless to null.
4. Attempt 1 claimed "M13 is implemented and checked" while the verifier still had 3 failures. Its own checks covered the
   new behaviour, not the hook names the verifier calls. Run the verifier-style check on the exact hook names.
5. Scope creep: drone movement and collisions belong to M15. Attempt 2 only added spawning, hooks and state reporting.
   Keep each milestone to its own section of the spec.

## spec_details.md
# Spec details that are easy to misread

- SPEC.md is SDD v1.2. Section 14 is the endless mode OVERFLOW; milestones M13–M20 are in it.
- 14.5: each chunk marker H, L, Z, F, W spawns an endless drone when the chunk is generated. Markers still become bits in tileAt.
- 14.10: the full endless object defines the state keys listed in codebase.md.
- Chunk generation: chunk 0 is always 'S'; later chunks use the 6-letter template pick from mulberry32(seed + 1000).
  Templates are taken from SPEC.md at build time, not retyped, to avoid mistyping.
- Projection (3D view): depth = d·forward; if depth < 0.05 there is no projection. Otherwise
  screenX = W/2 + f·xc/depth, screenY = H/2 − f·yc/depth, with f = (H/2)/tan(fov/2).
- Classic mode must keep its behaviour. Attempt 1 verified this with a classic-start check and a classic-after-endless equality check.

## workflow.md
# Workflow that worked

- Read the spec's milestone section and the current code before editing. Attempt 2 found endless code already present in sim.js and read the whole file first.
- Shell quoting: complex heredocs (nested braces with quotes, `$` expansions, `&&`/`||` chains) were rejected or needed approval.
  Write scripts with the Write tool into the scratchpad, then run them with a plain `node file.js`. Keep commands simple.
- Patch files with a script that asserts each anchor string matches exactly once before replacing (attempt 1: 22 replacements, then `node --check`).
  Use Edit for small single changes.
- Self-check order: `node --check` on changed JS, then a headless Playwright run against index.html with ?test=1,
  then a Node check of pure sim logic. Verify seeds against an independent mulberry32.
- Expected endless chunks (first 3 chunks, chunk 0 = 'S', later chunks use 'ABCDEF'[floor(gen()*6)] with gen = mulberry32(seed + 1000)):
  seed 1 -> SAB, 2 -> SCD, 7 -> SFB, 99 -> SDC, 12345 -> SEF.
- Endless init values (M13): gameMode 'endless', lives 1, level 1, bitsRemaining -1, topRow -47, bottomRow 0, glitchY 6.
  Endless object keys include chunks, topRow, bottomRow, glitchY, glitchSpeed, playTicks, distance, bestDistance, chain, bestChain, overflows, loadout, power, pickups, beam, fire, viewTop.
- Check the classic regression path too (classic start, and classic equal after an endless run). Attempt 1 skipped M1–M12 as a suite since none exists here.
- Final report should list exact verifier results and any failed or skipped checks.
