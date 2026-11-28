You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M18 — Power-ups. Make every acceptance criterion of M18 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M18.

Acceptance criteria of M18 (from SPEC.md section 11):
- **AC-18.1** [power] Loadout default, custom and invalid; pickup types follow `loadout[(j + k) % 3]`; `pickups` lists them.
- **AC-18.2** [power] Collecting activates the power-up for 360 ticks (event `powerup`, announcement); the timer counts only `playing` ticks and ends with `powerEnd`; a further pickup is a big bit (+60 ticks up to 600, +50 score).
- **AC-18.3** [power] Laser: `beam` follows Spark's direction up to 12 tiles and stops at walls; drones in it are destroyed for 100 points.
- **AC-18.4** [power] Freeze quarters drone speeds; bomb turns a deadly contact into an explosion of radius 4 and also explodes when time runs out.
- **AC-18.5** [power] Stealth: no death on contact, hunters wander, lancers are not sighted. Fire: burning trail for 120 ticks destroys drones, contacts destroy drones.
- **AC-18.6** [power] Magnet eats the bits within Manhattan distance 3 every tick.
- **AC-18.7** [render] 3D: pickups are drawn at `(x, 0.3, y)` in their type colours.

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-18.1 [power]: seed 3: pickups (generation order, type = loadout[(j + k) % 3]): expected [{"x":22,"y":-27,"type":"fire"},{"x":14,"y":-43,"type":"stealth"},{"x":10,"y":-56,"type":"magnet"},{"x":10,"y":-72,"type":"fire"},{"x":14,"y":-91,"type":"stealth"},{"x":10,"y":-104,"type":"magnet"},{"x":22,"y":-123,"type":"fire"},{"x":10,"y":-136,"type":"stealth"},{"x":10,"y":-152,"type":"magnet"},{"x":6,"y":-171,"type":"fire"}], got [{"x":6,"y":-171,"type":"fire"},{"x":10,"y":-152,"type":"magnet"},{"x":10,"y":-136,"type":"stealth"},{"x":22,"y":-123,"type":"fire"},{"x":10,"y":-104,"type":"magnet"},{"x":14,"y":-91,"type":

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_104856c070d7e4e7 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN, lane `main`)

Files: `index.html`, `css/style.css`, `js/audio.js`, `js/chunks.js`, `js/sim.js`, `js/main.js`, `js/render.js` (2D canvas), `js/view3d.js` (3D canvas).
- Scripts load as classic `<script src=... defer>` tags, `chunks.js` before `sim.js`. Keep it that way (file:// must work).
- `js/chunks.js`: OVERFLOW chunk templates S, A–F (SPEC §14.11), 16 rows x 27 cols, row 0 first.
- `js/sim.js`: one `createSim` closure. Key spots: `newWorld(seed, loadout)` (~line 396, chunk RNG `mulberry32(seed+1000)`), `endlessState()` (~1047, the state object the hook exposes), `reset(opts)` (branches on `opts.mode`; classic reset must set `endless` to null), `playingTick` (dispatches to the endless tick), `debug` object (test helpers), returned API `{s, reset, step, input, key, getState, debug, ...}`.
- Tile lookup and walkability dispatch on game mode; `tileXOf` is defined inside `createSim` because the endless world has no tunnel wrap.
- `js/main.js`: builds `window.SparkRun` (spec §6 hook). `SparkRun.endless.tileAt` wraps `sim.endlessTileAt`. Hook wrappers call `reset`/`step`/etc. and then redraw the 2D and 3D views synchronously. HUD toggling is by game mode.
- `js/render.js` and `js/view3d.js` take colours by name (drone `type` string → colour). New drone types need entries in both.
- Adding markup: HUD elements live in `index.html` (`#hud-chain`, `#hud-distance` for endless).

## milestones.md
# Milestone notes (spec: SPEC.md in the working directory)

Read section 11 for the acceptance criteria of the milestone and section 14 for endless rules. Section 6 is the hook contract.

- **M13 (endless world), accepted 123/123 on attempt 2.** `reset({mode:'endless'})` gives one life, level 1, `bitsRemaining` −1, and the §14.10 `endless` object. Chunks come from `mulberry32(seed+1000)`, chunk 0 is `S`. Generation keeps `topRow <= player.y − 40`, and must hold after a teleport of 400 rows. Emit `chunk` events.
- **M14 (glitch), accepted 129/129.** Glitch moves north during `playing` ticks only, by `v/60` with `v = min(6, 2 + 0.25×floor(playTicks/600))`, tripled while `glitchY − player.y > 20`. It does not move in `ready` or `paused`. Contact kills with `cause:'glitch'`, `lives:0`, `dying`, then `gameOver` after 90 ticks, and invulnerability does not protect. Drones behind the glitch (`glitchY − drone.y < 0.5`) are removed with `droneLost`.
- **M15 (drones), accepted 136/136.** Drones spawn from `H`, `L`, `Z`, `F`, `W` markers in row-major order, ids from 1 per game and increasing. Sleepers start asleep and wake at Manhattan distance ≤ 6. Hunter speed 6.5. `spawnDrone(type,x,y,dir?)` is in the hook. Use `setDrone(id, …)` without column wrapping in endless.
- **M16 (views), accepted 142/142.** 2D: `viewTop = player.y − 20`, glitch area painted with deterministic integer-hash noise (no `Math.random`). 3D endless `top` camera target `(13, 30, pz − 6)`, fov 50. Five drone colours and wall tops (`#166534`) are checked by pixel. Classic colours are unchanged.
- **Determinism (§7.11, §14.9):** `highScore` and `bestDistance` persist in localStorage by design. Exclude them when comparing two runs with the same seed.

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

- **Missing debug helpers crash the verifier.** M13 attempt 1 failed 3 criteria with `S.debug.clearDrones is not a function`. Every endless milestone's tests use `debug` helpers: `clearDrones`, `setDrone(id, …)` (by `id` in endless), `setGlitch(y)`, `setChain(n)`, `setFlags` (incl. `freezeGlitch`), `spawnDrone`. Implement each helper the spec names before anything else.
- **Endless games give no extra life.** Spec §14.1: guard the extra-life path in endless mode (M13 attempt 1 found this late).
- **Chain break needs real movement.** Stepping onto an empty tile emits `chainBroken`. Teleporting with `setPlayer` is not a tile change, so tests that teleport will look wrong. Test chain breaks by moving with input.
- **Glitch contact threshold is 0.5 tiles** (`glitchY − player.y < 0.5` kills). Test with the glitch closer than 0.5, not 0.8.
- **Drone sight/contact edge cases.** A wall on the row blocks sight, so a lancer correctly does not charge. A sleeper placed on Spark's tile wakes and kills. A drone next to Spark may kill in one tick. Set up test positions with clear lines of sight.
- **2D canvas is stale until the next animation frame.** Pixel tests read right after `step()` see the old frame. Repaint synchronously inside the hook wrappers in `main.js`. (M16 needed this.)
- **Static greps are literal.** Do not write `Math.random`, `eval`, `new Function`, or `http(s)://` even in comments. M15 had a `https?://` match only in an SVG namespace, and M16 reworded a comment for this reason.
- **Chunk templates are data.** Copy them from §14.11 exactly and check by script (length, row count, equality with the spec text). Do not hand-count corridor openings; the simulation reads the template directly.
- **Classic regression:** shared helpers (tile lookup, `tileXOf`, `reset`, debug) are touched by endless work. Re-run a classic soak after every change. Classic `reset()` must restore `endless = null`, and classic HUD must stay hidden.

## workflow.md
# Workflow that worked

- Read SPEC.md in chunks (`grep -n "^## \|^### "` then `sed -n`), focusing on §6, §11 for the milestone, and §14. Plan from the ACs, not from memory.
- Check the existing code before editing. M13 found most endless logic was already present, so the real gaps were the debug helpers and small rules. Grep for `endless`, `glitch`, `drone` first.
- Keep classic paths behaviour-identical. Guard endless-only code with the game mode check.
- Verify with a Playwright script on `file://…/index.html?test=1` plus a soak (random input, many ticks, check invariants and console errors). Use the Node `vm` approach for pure-sim checks.
- Write test scripts with the file-write tool into the scratchpad. Bash calls that combine `cd`, heredocs with braces/quotes, or several operations were rejected and cost retries. Run one simple `node <absolute path>` per call.
- Before finishing, grep the shipped files for banned literals (`https?://`, `Math.random`, `eval`) and syntax-check JS.
- Test bugs were common (wrong expectations, teleports, wrong row). When a check fails, first confirm the expectation against the spec before changing the code.
