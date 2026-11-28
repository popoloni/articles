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

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_raw (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## sessions.md
# Session notes (uncurated)

## M13 attempt 1 — verifier 120/123 — failing: AC-13.4: test crashed: page.evaluate: TypeError: S.debug.clearDrones is not a function; AC-13.5: test crashed: page.evaluate: TypeError: S.debug.clearDrones is not a function; AC-13.6: test crashed: page.evaluate: TypeError: S.debug.clearDrones is not a function
Milestone M13 (endless world) is implemented. I checked it with Playwright in a headless browser: all 7 M13 acceptance criteria pass, and a classic regression pass shows no new failures.

**What changed**

- **`js/chunks.js` (new):** the seven chunk templates `S`, `A`–`F` from SPEC §14.11. I checked them against the spec text by script: exact match, 16 rows of 27 columns each.
- **`js/sim.js`:**
  - `reset({ mode: 'endless', … })` starts an endless game: one life, level 1, `bitsRemaining` −1, and an `endless` object with the §14.10 fields. A classic `reset()` restores the classic state and sets `endless` to null.
  - Chunks are generated from `mulberry32(seed + 1000)`, with chunk 0 fixed as `S`. Generation keeps `topRow` at or below `player.y − 40` after every tick and emits `chunk` events.
  - `tileAt` returns template characters (drone markers become `.`) and `null` outside columns 0–26, above row 0, and for ungenerated rows.
  - Spark starts at (13, −2) facing up and moves north at 7.5 tiles/s. Walls and the side columns block it,

## M13 attempt 2 — verifier 123/123
M13 is in place. The verifier's crashes came from `S.debug.clearDrones` not existing, and that is now fixed. I checked every M13 criterion in headless Chromium over `file://`, and the checks pass. The verifier makes the final call.

**What changed** (all in `js/sim.js`, debug section):
- Added `debug.clearDrones()`, `debug.setGlitch(y)` and `debug.setChain(n)`. All three work only in the endless game, which is what the spec asks for.
- `debug.setFlags` now accepts `freezeGlitch`, stored for M14.
- In the endless game, `debug.setDrone` finds drones by `id` as 14.10 specifies. Classic still uses names.

The existing endless code already covered the rest: the reset fields, the `mulberry32(seed + 1000)` chunk sequence, `tileAt`, generation, Spark's movement and scoring. I also checked all seven chunk templates against spec 14.11, and they match exactly with 27-character rows.

**Results from my harness** (scratchpad, not in the project):
- AC-13.1 to AC-13.6 pass.
- AC-13.7 passes for determinism and for the classic reset after an endless

## M14 attempt 1 — verifier 129/129
M14 is implemented in `js/sim.js`. My Playwright checks pass for AC-14.1 to AC-14.6, and the classic game still starts as before with no page errors.

**What changed**
- **Glitch movement (14.4):** during `playing` ticks the glitch moves north by `v/60`, where `v = min(6, 2 + 0.25 × floor(playTicks/600))`, tripled while `glitchY − player.y > 20`. It does not move in `ready` or `paused`. `glitchSpeed` reports the `v` of the latest tick.
- **Glitch contact:** when `glitchY − player.y < 0.5` the glitch kills Spark. It emits `death` with `cause: 'glitch'` and `lives: 0`, enters `dying`, and reaches `gameOver` after 90 ticks. `invulnerable` does not protect against it.
- **Drones:** a drone with `glitchY − drone.y < 0.5` is removed with a `droneLost` event. No drones spawn yet, so this path is not exercised.
- **Discarding:** rows more than 2 south of the glitch are set to `null` permanently, so `tileAt` returns `null` and they cannot be entered.
- **`freezeGlitch`:** stops the glitch from moving but not from killing. `setGlitch` already e

## M15 attempt 1 — verifier 136/136
M15 (endless drones) is implemented in `js/sim.js`, with small colour additions in `js/render.js` and `js/view3d.js`. My own checks pass, but the verifier decides acceptance.

**What changed**
- **Spawning (AC-15.1):** chunk generation now spawns a drone for each `H`, `L`, `Z`, `F`, `W` marker, in row-major order. Ids start at 1 per game and increase. Start `dir`s are hunter left, sleeper left, lancer down, faller down, sweeper right. Sleepers start asleep. `spawnDrone(type, x, y, dir?)` is added to the hook. `clearDrones` and `setDrone(id, …)` were already in place, and `setDrone` no longer wraps columns in the endless world.
- **Per-type AI (AC-15.2 to 15.5):**
  - Hunter: speed 6.5, targets Spark's tile, uses the classic decision rule.
  - Sleeper: wakes at Manhattan distance ≤ 6, sleeps again beyond 12.
  - Lancer: sighted along a clear row or column within 12 tiles, charges at 10 tiles/s, stops at a wall, never sighted through walls.
  - Faller: speed 4, follows the spec's side rule.
  - Sweeper: speed 5, reverses at walls.
- **C

## M16 attempt 1 — verifier 142/142
M16 (endless views) is implemented, and my own browser checks for all six criteria pass. The independent verifier makes the final call.

**What changed**

- **`js/render.js` (2D):**
  - The view scrolls to `viewTop = player.y − 20`. Walls, bits, cores, drones and Spark are drawn at their rows relative to that top.
  - Every pixel whose world row is south of `glitchY` is painted with deterministic red noise (red 150–249, green and blue 0–31). It uses an integer hash, not `Math.random`.
  - Classic drawing is unchanged.
- **`js/view3d.js` (3D):**
  - Endless `top` target is `(13, 30, pz − 6)`, fov 50. Chase and first targets are unchanged.
  - The endless maze is read through `endlessTileAt`, limited to live rows within 30 rows of the camera. It draws wall boxes, bits, cores and power-up markers.
  - The glitch is a `#ef4444` quad at `Z = glitchY`, sorted by its centre.
  - Drone colours cover all five endless types. A sleeper that is asleep is darker.
  - In `first` mode Spark is no longer drawn, in both classic and endless games.
- **
