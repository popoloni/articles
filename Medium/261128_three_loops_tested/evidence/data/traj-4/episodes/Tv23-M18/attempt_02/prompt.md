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

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-18.7 [render]: magnet pickup at (22, -27): pixel at projected (507.6, 321.0) is rgb(6,18,12), expected rgb(96,165,250)

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_9d0ec7ef84ba6d75f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (M13+)

Layout (plain HTML/CSS/JS, no build, no external URLs, no Math.random, no eval/new Function):
- index.html loads with `defer`: js/endless.js, js/sim.js, js/audio.js, js/render.js, js/view3d.js, js/main.js. HUD lives there; `#hud-chain`, `#hud-distance` (M16) shown in endless, hidden in classic.
- Tiles: classic reads `s.tiles`; endless reads `s.endless.grid[-y][x]`.
- js/main.js: wraps every `sim.debug` key automatically (no change needed for new debug methods). HUD text, show/hide, announcer.
- js/endless.js: `TEMPLATES` (S, A–F; 27 cols x 16 rows, row 0 first), mulberry32, chunk rule; `window.SparkEndless`.
- js/render.js (2D), js/view3d.js (3D) read sim state only. Drone colours keyed by `d.name`; add an entry for each new name.

Endless (spec 14):
- `reset({mode:'endless'})`: lives 1, Spark (13,-2) facing up, topRow -47, chunks ['S','A','B']; chunk j>=1 uses mulberry32(seed+1000). Classic reset sets endless null.
- tileAt: row -47 generated, row -48 null, y>0 null. No tunnel wrap.
- `endlessTick()` order (14.4): Spark, drones, collisions, overload, glitch. Keep it.
- Debug (14.10): setGlitch(y), setChain(n), clearDrones (no-ops in classic); setFlags({freezeGlitch}) stops the glitch but it still kills on contact.
- debug.spawnDrone returns id; debug.setDrone(id, props). getState().drones has `id` in endless only.

Chain and overflow (M17, AC-17.x):
- Chain counting and break already existed in `endlessEat` (bands 10/20/30/40; 1st–64th bit = 10, 65th = 20). Chain state is in `s.endless`.
- `endlessOverflow()` runs right after the bit that brings chain to 256: destroys all drones (+100 each), `overflows++`, chain = 0, emits `overflow`, then calls the `onOverflow` hook; main.js announces "Overflow".
- getState exposes top-level `chain`, `bestChain`, `overflows` as well as `endless`.
- `debug.setChain(n)` is a plain setter and does not fire overflow.

Views (M16): 2D endless `viewTop = player.y − 20`; 3D endless `top` (13, 30, pz − 6), fov 50, camera snaps on reset then glides. Glitch: red-dominant pixels south of the front in 2D; red quad in 3D.

Overload: endless ticksLeft 360 (classic uses overloadDuration(level)); `flashing` at ticksLeft <= 120.

Glitch (M14): `s.endless.glitchY` (6), base speed 2, moves in `endlessTick()`. Catch-up ×3 while glitchY − player.y > 20; `glitchSpeed` reports base × mult. `die('glitch')` sets lives 0, ignoring `invulnerable`.

## drones.md
# Endless drones (M15, spec 7.5 and 14.5; colours M16)

Spawning:
- Generating a chunk spawns one drone per marker H, L, Z, F or W, scanning row 0 first, left to right.
- Ids start at 1 per game and increase. Keep `drones` sorted by id.
- Start states and dirs follow the 14.5 table; a sleeper starts `asleep`.

Behaviour:
- Turns follow the 7.5 rule (`chooseDir`): walkable neighbours, excluding the reverse of the current dir.
- Hunter targets Spark through the same rule. Sleeper wakes by a Manhattan-distance rule (threshold in the spec's drone AI section).

Colours (M16):
- Endless names seen so far: hunter, lancer, sleeper, faller, sweeper. Each needs a colour entry in both render.js (2D) and view3d.js (3D).
- An asleep drone draws in #475569 (2D).

Hooks and tests:
- Address endless drones by id (setDrone(id, props)), not by name.
- To test a collision, put the drone on Spark's tile. A drone next to a pinned Spark walks away.

Classic path: drone names hunter, scout, pincer, drifter. Keep unchanged. Check that classic after endless equals a fresh classic reset.

## milestones.md
# Milestone status (from the sessions)

- M13 (endless world, spec 14): done. Attempt 2 passed 123/123. Attempt 1 passed 120/123 (missing `debug.clearDrones`).
- M14 (glitch, 14.1–14.4): done. Attempt 2 passed 129/129 after `glitchSpeed` reported ×3. Attempt 1 (128/129) wrongly claimed done.
- M15 (endless drones, 7.5 and 14.5): done. Attempt 1 passed 136/136. See drones.md.
- M16 (endless views, six ACs): done. Attempt 1 passed 142/142 (~23 turns, $0.095). Earlier suites not rerun.
- M17 (chain and overflow, AC-17.1–17.5): done. Attempt 1 passed 147/147 (26 turns, $0.032). Added `endlessOverflow()`, top-level getState chain/bestChain/overflows, "Overflow" announcer. Browser check: `#hud-chain` resets to 0 after overflow, no page errors. Earlier suites not rerun.
- Carry forward: build on `endlessEat`, `endlessOverflow`, `endlessTick()`. Keep endless and classic separate. Address endless drones by id.
- M18–M20: no session records yet. Grep the code for what already exists before editing (M17 found chain logic already present).

## pitfalls.md
# Pitfalls that failed the verifier or cost attempts

Most failures were wrong expectations in the agent's own checks, not game bugs. Derive each expected value from the spec rule and the real maze or state.

1. Missing debug hook (M13 attempt 1: 120/123). `S.debug.clearDrones` did not exist. Call every hook named in the spec's test-hook section through `S.debug.<name>`; do not trust a code read.
2. Template parser off by one: every template showed DIFF. Skip the opening fence after "Template `X`:", read to the closing fence, check 27x16.
3. Derived values must match the tick (M14 attempt 1: 128/129). `glitchSpeed` showed base 2, not ×3. Any speed or distance in getState must be the value the tick applied.
4. Self-check passed, verifier failed (M14 attempt 1). Check each AC's exact observable field before claiming done.
5. Harness errors in M15 attempt 1 (the agent's own checks; verifier passed): wrong hook path (`S.clearDrones`); hunter placed one tile away from pinned Spark (put it on Spark's tile); faller wall-step expectation (work the 7.5 rule against the maze); glitch crept up and killed Spark (reset fresh per section).
6. Maze and timing: check the maze before asserting a tile ((1,0) is `.`; wall at (13,-6) stops Spark at y=-5). Measure speed over 8 ticks at 7.5 tiles/s. Freeze the glitch for speed tests.
7. Full-file rewrite caused a classic regression (M16): classic bit loop read static MAZE, so eaten bits reappeared. Classic reads `s.tiles`, endless reads `s.endless.grid`. Prefer targeted Edits; diff classic after any rewrite.
8. HUD id missing from index.html (M16: `#hud-chain`, `#hud-distance`). Grep index.html before wiring main.js to an id.
9. Earlier suites not rerun (M16, M17). Run the classic-after-endless diff and the 3000-tick classic compare on every milestone.
10. Re-implementing existing logic (M17): chain bands and break were already in `endlessEat`; only overflow at 256 was new. Grep for the feature first.
11. Bad fixture (M17 attempt 1): the chain-break case picked a bit with no empty neighbour. Eat one bit first to make an empty tile, then walk Spark into it tick by tick.
12. `debug.setChain(n)` only sets the number; it does not fire overflow. Trigger overflow by eating the bit that reaches 256.

## workflow.md
# Workflow that worked

Reading the spec (SPEC.md ~73 KB; never `cat` it):
- Run `grep -n '^#'`, then `sed -n` only the needed ranges:
  - M13: 3, 14, AC-13.x, AC-20.4. M14: 14, AC-14.x. M15: 6, 7.5, 14.4–14.5.
  - M16: "M16 — Endless views" (AC-16.x). M17: 14 (AC-17.x), 14.10 (hooks), 7.11 (score).
- Map each `AC-n.m` to its code and note the exact observable field and whether it is base or effective.

Finding code: grep names first (`chain|overflow|viewTop|glitch|hud-|gameMode|endless`), then read in ranges. M17 took 26 turns, $0.032; M16 took 23 turns, $0.095; M15 took 42 turns, $0.288.

Editing:
- Targeted Edits. Keep classic unchanged; guard new logic with `gameMode === 'endless'`.
- Put new static data in its own js file loaded from index.html.
- Avoid whole-file rewrites of render.js or sim.js.

Self-checks that caught real problems:
- Node script loading the real js with a stub `window`; use `window.SparkSim.create` for sim checks.
- Playwright against index.html over file://: one check per AC (pixels, fields, announcer text, HUD shown in endless and hidden in classic), and no page errors (M17: `errors: []`).
- Probe with `reset({mode:'endless', seed:1, phase:'playing'})`; `ready` does not move the glitch or Spark.
- Fresh reset per section. Stress: 20,000 ticks per mode, no exceptions.
- Classic-after-endless diff; 3000 classic ticks against a fresh run.
- Static greps: no `https?://` outside SVG, no `Math.random`, no `eval`/`new Function`.
- Before reporting done, run a verifier-style check of every AC and rerun earlier milestones' checks.

Pattern across milestones: attempt 1 passed (M15, M16, M17) when the agent grepped for existing code and checked each AC's exact field. Failed or overclaimed attempts (M13, M14) skipped a hook call or declared completion before checking the field.

Tooling:
- Heredocs with braces or quotes were rejected: write scripts with the Write tool and run `node <file>` as one command. Keep check scripts out of `js/` and `index.html`.
- Compound bash (`&&`, `;`, pipes, `cd`, `$(...)`) triggers approval.
- A Write outside the working folder was refused (M17); keep scripts inside it.
