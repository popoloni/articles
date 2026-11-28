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

Memory store mem_77993faf5b63432c (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN)

- `index.html` loads scripts in order; `js/endless-data.js` must load BEFORE `js/sim.js`.
- `js/sim.js`: classic IIFE, no DOM, no wall-clock time. Holds MAZE, `reset(opts)`, tick logic, `debug` object, state snapshot, endless code. Grep names; line numbers drift.
  - `reset({mode:'endless'})` -> `gameMode:'endless'`, `endless` object (counter field is `overflows`). Classic -> `endless:null`. Classic maze is 29 rows.
  - Endless state lives in `s.endless`; module flag `ENDLESS` makes wrapping and tile lookup endless-aware (no column wrap in endless).
  - Endless constants: top of endless block (`ENDLESS_START=[13,-2]`, `ENDLESS_OVERLOAD=360`, `ENDLESS_GLITCH_START=6`).
  - Chunks: generated after every tick and reset with `mulberry32(seed + 1000)`; chunk 0 is template `S`; only added, never dropped.
- Drones (M15): endless drone functions (spawn, movement, wake, collisions) sit just before `endlessPlayingTick`. Classic drones (fixed 4) are separate.
  - Spawn from chunk markers `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper; row-major order, ids from 1.
  - `getState().drones` reports endless drones.
- Glitch (M14): `glitchTick`/`glitchKill` run at step (5) of the endless tick; `freezeGlitch` is in default flags and `setFlags`. M15 also edited the glitch-removal step, so re-run glitch checks after touching this area.
- `js/endless-data.js`: data only. `TEMPLATES` S, A–F, 16 rows x 27 chars, row 0 northernmost. Generate or verify with a script, never retype.
- `js/main.js`: `TEST_MODE` from `?test=1`. Every key of `sim.debug` is wrapped onto `SparkRun.debug`, so new `sim.debug` functions reach tests. Endless tile lookup is `SparkRun.endless.tileAt` (there is no `S.endlessTileAt`).
- Debug hooks (exact names): `clearDrones()` (endless only, no-op in classic), `spawnDrone(type, x, y, dir?)` returns id, `setDrone(id, …)`.
- `js/render.js`, `js/view3d.js` read `s.tiles` (stale in endless), `s.drones`, `s.bonus`, `s.player`. They do not draw endless tiles yet (planned M16).

## milestones.md
# Milestone status (from verifier results)

- M13 (endless generation, movement, scoring): passed 123/123 on attempt 2; attempt 1 failed on a missing `debug.clearDrones` hook.
- M14 (glitch): passed 129/129 on attempt 1.
- M15 (endless drones, AC-15.x): passed 136/136 on attempt 1. The agent's own 30 Playwright checks passed before the verifier ran.
- M16 is planned to draw endless tiles in `render.js`/`view3d.js`. M16–M20 follow the same spec and layout; expect checks on `sim.debug` hooks, seeded randomness, no network, and classic and glitch regressions.

## pitfalls.md
# Pitfalls that failed the verifier or cost turns

- **Missing debug hook (M13, 120/123):** `S.debug.clearDrones is not a function`. The verifier calls `SparkRun.debug.<name>`; every name it uses must exist on `sim.debug` (no events, no score for `clearDrones`). Grep the spec for every `debug.` name before finishing.
- **Missing mechanic (M14):** the glitch had no code, though chunks, tile lookup and overload existed. Grep the milestone's keyword (`glitch`, `drone`) first; implement if absent.
- **Wrong names in edits and tests (M15):** `S.endlessTileAt` does not exist (use `SparkRun.endless.tileAt`); an Edit on `overloads:` failed because the field is `overflows`. Grep exact text before editing.
- **Harness bugs look like game bugs:** a `page.evaluate(fn)` wrapper that drops its argument causes TypeErrors. Forward args; use `S.debug.*`, not `S.*`.
- **Chasers placed at fixed rows miss:** Spark moves about 7.5 tiles per 60 ticks. Read Spark's position after stepping, then place the chaser behind it (M14).
- **Do not assert hand-traced drone paths (M15):** a faller's turn and drop through a gap was the spec rule working; the assertion was wrong. Derive moves from the decision rule at each tile centre.
- **Test at the tick the rule fires:** e.g. a wall is hit one tick after Spark reaches a tile centre.
- **Count events once:** the same bit event can appear in two lists.
- **Do not hard-code map sizes or assume chunk removal.** Chunks are only added.

## spec_notes.md
# Spec details that are easy to misread (SPARK RUN, SDD v1.2)

- `SPEC.md` is the single source of truth. M13–M20 add endless mode OVERFLOW (section 14). Acceptance criteria are in section 11, grouped by id (AC-13.x generation, scoring, AC-14.x glitch, AC-15.x drones).
- A3: no network, no `http(s)://` URLs in `index.html`, `css/`, `js/` (the SVG namespace is the only exception). A5: gameplay randomness only from the seeded generator.
- Section 14.11: seven chunk templates (S, A–F), 16 rows x 27 characters each. Copy by script.
- Section 13.6: while the view is `3d` the scene draws every frame, including test mode; in `2d` nothing draws and `stats().draws` does not increase. 3D: `depth < 0.05` means no projection; `f = (H/2)/tan(fov/2)`.
- Drones (7.1–7.5): states `active`, `frightened`, `returning`, `asleep` (sleepers start asleep).
- Drone decision rule (7.5): at each tile centre an `active` or `returning` drone picks from walkable neighbours, excluding the reverse of its current `dir`, using the rule's distance criterion toward its target. Work the choice out per tile when writing expected paths.
- Targets as implemented in M15: hunter chases Spark's tile at speed 6.5; pincer reflects the hunter's position through the first drone; scout aims about 4 tiles ahead of the hunter.
- Glitch (M14, verified): starts at y=6, speed 2; does not move in `ready` or `paused`; moves speed/60 tiles per playing tick. Speed `min(6, 2 + 0.25 × floor(playTicks / 600))`. Catch-up ×3 when more than 20 tiles behind Spark. Contact when `glitchY − player.y < 0.5`: lives to 0, `death` with `cause:'glitch'`, phase `dying`; `invulnerable` does not block it.
- Check exact tick and event semantics in the spec before asserting.

## workflow.md
# Workflow that worked

- Start by reading the milestone's spec section and acceptance criteria, then `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep the milestone keywords (`endless`, `debug`, `gameMode`, `glitch`, `drone`) first; partial work may exist.
- Confirm helper behaviour and exact text before editing. Order that passed: flag plumbing, then the mechanic at its tick-order step, then debug hooks.
- Smallest fix first: reading the verifier message and adding the missing hook (M13 attempt 2) took 22 turns and $0.135; the rewrite in attempt 1 took 49 turns and $0.387.
- Results on first attempt: M14 25 turns, verifier 129/129. M15 31 turns, $0.095, verifier 136/136. Both used one Playwright test file with one assertion per AC plus classic regressions, and a probe script to print spawned entities before asserting.
- Verify with headless Chromium (Playwright via `require('playwright')`) in `?test=1` mode. Check for page errors. Keep a small regression smoke test (classic reset/step, glitch, endless generation) in the scratchpad, since earlier suites may be unavailable.
- Static self-checks before finishing: grep `Math.random` (must be seeded), `http(s)://` outside the SVG namespace, and stray files in `js/` and `css/`. `node --check js/sim.js` after edits.
- Keep scratch files in the scratchpad, never in the project.
- Shell guard: chained commands (`cd && ...`, `a; b`), `sed -i`, and brace-with-quote expansions get blocked. Use Edit/Write for changes, the Grep tool for searches, and one simple command at a time.
- Verifier results are the acceptance signal. An agent's own Playwright pass is not acceptance until the verifier runs; report failures faithfully.
