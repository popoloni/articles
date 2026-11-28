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

Memory store mem_3334ddeee2bedfd5 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN)

- `index.html` loads scripts in order; `js/endless-data.js` must load BEFORE `js/sim.js`. Holds the HUD elements, including `#hud-chain` and a distance item (M16); both are hidden in classic and shown in endless.
- `js/sim.js`: classic IIFE, no DOM, no wall-clock time. Holds MAZE, `reset(opts)`, tick logic, `debug` object, state snapshot, endless code. Grep names; line numbers drift.
  - `reset({mode:'endless'})` -> `gameMode:'endless'`, `endless` object (counter field is `overflows`). Classic -> `endless:null`. Classic maze is 29 rows.
  - Endless state lives in `s.endless`; module flag `ENDLESS` makes wrapping and tile lookup endless-aware (no column wrap in endless).
  - Endless fields include `chain`, `bestChain`, `distance`, `bestDistance`. `overflowNow()` resets `chain` to 0 and emits `overflow`.
  - Endless constants: top of endless block (`ENDLESS_START=[13,-2]`, `ENDLESS_OVERLOAD=360`, `ENDLESS_GLITCH_START=6`).
  - Chunks: generated after every tick and reset with `mulberry32(seed + 1000)`; chunk 0 is template `S`; only added, never dropped.
  - Power-up pickups `P` were not collected as of M16 (comment in sim.js).
- Drones (M15): endless drone functions (spawn, movement, wake, collisions) sit just before `endlessPlayingTick`. Classic drones (fixed 4) are separate.
  - Spawn from chunk markers `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper; row-major order, ids from 1.
  - `getState().drones` reports endless drones.
- Glitch (M14): `glitchTick`/`glitchKill` run at step (5) of the endless tick; `freezeGlitch` is in default flags and `setFlags`. M15 also edited the glitch-removal step, so re-run glitch checks after touching this area.
- `js/endless-data.js`: data only. `TEMPLATES` S, A–F, 16 rows x 27 chars, row 0 northernmost. Generate or verify with a script, never retype.
- `js/main.js`: `TEST_MODE` from `?test=1`. Every key of `sim.debug` is wrapped onto `SparkRun.debug`. Endless tile lookup is `SparkRun.endless.tileAt` (there is no `S.endlessTileAt`). Main passes the endless tile lookup to both renderers and drives the chain/distance HUD from endless state.
- Debug hooks (exact names): `clearDrones()` (endless only, no-op in classic), `spawnDrone(type, x, y, dir?)` returns id, `setDrone(id, …)`, `setChain(n)` (M16; endless only, sets `chain` to max(0, floor(n)) and raises `bestChain`).
- `js/render.js` (2D, M16): endless branch with `viewTop = player.y − 20`; tiles read through `tileAt`; walls, bits, cores, drones and Spark placed by world row; every pixel below the glitch front is overwritten with red noise. The wall-outline code is shared with classic's cached walls.
- `js/view3d.js` (3D, M16): endless `top` camera target `(13, 30, pz − 6)`, pitch π/2, fov 50. Endless walls, bits, cores and pickups drawn within 30 rows of the camera. Drone colours cover all five types; asleep sleepers `#475569`. Glitch is a quad at `Z = glitchY` in `#ef4444`, sorted by centre. Spark is not drawn in `first` mode.

## milestones.md
# Milestone status (from verifier results)

- M13 (endless generation, movement, scoring): passed 123/123 on attempt 2; attempt 1 failed on a missing `debug.clearDrones` hook.
- M14 (glitch): passed 129/129 on attempt 1.
- M15 (endless drones, AC-15.x): passed 136/136 on attempt 1. The agent's own 30 Playwright checks passed before the verifier ran.
- M16 (endless views, AC-16.x): attempt 1 scored 141/142; AC-16.6 failed on missing `debug.setChain`. Attempt 2 added `setChain` (endless only) and scored 142/142. Both attempts implemented endless drawing in `render.js`/`view3d.js` and the chain/distance HUD.
- M17–M20 follow the same spec and layout. Expect checks on `sim.debug` hooks, seeded randomness, no network, and classic and glitch regressions. Hook gaps have caused two of the four failed attempts so far.

## pitfalls.md
# Pitfalls that failed the verifier or cost turns

- **Missing debug hook, recurring (M13 120/123; M16 141/142):** M13 failed on `S.debug.clearDrones is not a function`; M16 failed AC-16.6 on `S.debug.setChain is not a function`, even though the mechanic and rendering were otherwise complete. The verifier calls `SparkRun.debug.<name>`. Before finishing, collect every `debug.` name the milestone's ACs use (and the debug-hook table in the spec), and confirm each exists on `sim.debug`.
- **Missing mechanic (M14):** the glitch had no code, though chunks, tile lookup and overload existed. Grep the milestone's keyword (`glitch`, `drone`, `chain`) first; implement if absent.
- **Wrong names in edits and tests (M15):** `S.endlessTileAt` does not exist (use `SparkRun.endless.tileAt`); an Edit on `overloads:` failed because the field is `overflows`. Grep exact text before editing.
- **Harness bugs look like game bugs:** a `page.evaluate(fn)` wrapper that drops its argument causes TypeErrors. Forward args; use `S.debug.*`, not `S.*`.
- **Pixel probes can sample off-canvas (M16):** a probe read `[0,0,0]`, which meant the point was outside the canvas, not that the colour was missing. Confirm the sample point is on canvas, or scan for the expected colour (`#ef4444` found 37,240 pixels this way).
- **Chasers placed at fixed rows miss:** Spark moves about 7.5 tiles per 60 ticks. Read Spark's position after stepping, then place the chaser behind it (M14).
- **Do not assert hand-traced drone paths (M15):** a faller's turn and drop through a gap was the spec rule working; the assertion was wrong. Derive moves from the decision rule at each tile centre.
- **Test at the tick the rule fires:** e.g. a wall is hit one tick after Spark reaches a tile centre.
- **Count events once:** the same bit event can appear in two lists.
- **Do not hard-code map sizes or assume chunk removal.** Chunks are only added.
- **Whole-file rewrites widen the blast radius (M16 attempt 1):** it rewrote `render.js` and `view3d.js` in full. The failure was only a hook, so prefer targeted Edits for small gaps.

## spec_notes.md
# Spec details that are easy to misread (SPARK RUN, SDD v1.2)

- `SPEC.md` is the single source of truth. M13–M20 add endless mode OVERFLOW (section 14). Acceptance criteria are in section 11, grouped by id (AC-13.x generation, scoring, AC-14.x glitch, AC-15.x drones, AC-16.x endless views). M16 starts at about line 569 ("### M16 — Endless views").
- AC tags matter: `[hook-contract]` ACs need the named debug hooks to exist; `[dom]` ACs check the rendered HUD/page; `[ai]` ACs check drone behaviour.
- The debug-hook table near `debug.eatBits(n)` (about line 143) lists the hook names the verifier calls. Check it, not only the ACs.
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

- Start by reading the milestone's spec section and acceptance criteria, then `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep the milestone keywords (`endless`, `debug`, `gameMode`, `glitch`, `drone`, `chain`) first; partial work may exist.
- Confirm helper behaviour and exact text before editing. Order that passed: flag plumbing, then the mechanic at its tick-order step, then debug hooks, then HUD/render.
- Smallest fix first: adding a single missing hook after reading the verifier message took 15 turns, $0.018 (M16 attempt 2) and 22 turns, $0.135 (M13 attempt 2). A full rewrite took 49 turns, $0.387 (M13 attempt 1).
- Results on first attempt: M14 25 turns, verifier 129/129. M15 31 turns, $0.095, verifier 136/136. Both used one Playwright test file with one assertion per AC plus classic regressions, and a probe script to print spawned entities before asserting.
- Verify with headless Chromium (Playwright via `require('playwright')`) in `?test=1` mode. Check for page errors. Keep a small regression smoke test (classic reset/step, glitch, endless generation, classic HUD hidden) in the scratchpad.
- Static self-checks before finishing: grep `Math.random` (must be seeded), `http(s)://` outside the SVG namespace, and stray files in `js/` and `css/`. `node --check js/sim.js` after edits.
- Keep scratch files in the scratchpad, never in the project.
- Shell guard (hit in both M16 attempts): heredocs containing a brace next to a quote, and `cd … && … > file` compound commands, get blocked. Write scripts with the Write tool, run one simple command at a time, and use Edit for changes and Grep for searches.
- Verifier results are the acceptance signal. An agent's own Playwright pass is not acceptance until the verifier runs; report failures faithfully and say when the verifier has not run.
