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

Memory store mem_91f9dd99aa61ec98f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (M13+)

Layout (plain HTML/CSS/JS, no build, no external URLs, no Math.random, no eval/new Function):
- index.html loads with `defer`: js/endless.js, sim.js, audio.js, render.js, view3d.js, main.js. HUD ids `#hud-chain`, `#hud-distance` (endless only). Grep index.html before wiring a new id.
- Tiles: classic reads `s.tiles`; endless reads `s.endless.grid[-y][x]`.
- render.js (2D) and view3d.js (3D) read INTERNAL sim state `s`, not getState(). A getState-only field (e.g. `s.endless.pickups`) is not drawable; grep the stored field name.
- main.js: wraps every `sim.debug` key; HUD, announcer, `setCamera(m)`, `window.SparkRun.reset` (also calls `view3d.snap()`).
- endless.js: `TEMPLATES` (S, A–F; 27x16, row 0 first), mulberry32, chunk rule; `window.SparkEndless` (CHUNK_ROWS).
- Drone colours keyed by `d.name`; add an entry in both render.js and view3d.js.

Endless (spec 14):
- tileAt routes to `endlessTileAt` when `isEndless()`; row -47 generated, row -48 null, y>0 null; no wrap.
- `endlessTick()` order (14.4): Spark, drones, collisions, overload, glitch. Keep it.
- Debug: setGlitch, setChain, clearDrones, setPlayer(tx,ty,dir) (calls ensureChunks), spawnDrone (returns id), setDrone(id, props). Glitch freeze: setFlags({freezeGlitch}).

Chain and overflow (M17): `endlessEat` holds chain bands (10/20/30/40) and break. `endlessOverflow()` runs after the bit that reaches 256: drones destroyed (+100 each), overflows++, chain 0, emits `overflow`, calls `onOverflow`. `debug.setChain` is a plain setter.

Power-ups (M18): see powerups.md.

Shell (M19, title/overlays/persistence):
- sim.js: title-phase `KeyE` starts endless (seed 1, default loadout, phase `ready`). Grep `KeyE` and `PHASES` (phase list near the top of sim.js). This was the only sim.js change.
- sim.js state has `bestDistance` (kept across resets, next to `gameMode`). In getState() read it under `endless`; the top-level field is null on the title screen.
- main.js `onPhase(phase, prev, s)` switch drives the announcer: endless game over says `Distance n`; classic still says `Game over`.
- main.js overlays: title shows `OVERFLOW`, a press-E hint, and `BEST DISTANCE n` when above 0. Endless game over shows `GAME OVER`, `DISTANCE n`, `SCORE n`. Classic overlay unchanged.

Views: 2D endless viewTop = player.y − 20; 3D endless top (13, 30, pz − 6), fov 50. Camera snaps on reset and glides only on ticks.

Overload: endless ticksLeft 360; `flashing` at ticksLeft <= 120.

Glitch (M14): `s.endless.glitchY` (6), base speed 2, moves in `endlessTick()`; catch-up ×3 while glitchY − player.y > 20; `glitchSpeed` reports base × mult. `die('glitch')` ignores `invulnerable`.

## drones.md
# Endless drones (M15, spec 7.5 and 14.5; colours M16)

Spawning:
- Generating a chunk spawns one drone per marker H, L, Z, F or W, scanning row 0 first, left to right.
- Ids start at 1 per game and increase. Keep `drones` sorted by id.
- Start states and dirs follow the 14.5 table; a sleeper starts `asleep`.

Behaviour:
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

- M13 (endless world, spec 14): done. Attempt 2 passed 123/123.
- M14 (glitch): done. Attempt 2 passed 129/129 after `glitchSpeed` reported ×3.
- M15 (endless drones): done. Attempt 1 passed 136/136. See drones.md.
- M16 (endless views): done. Attempt 1 passed 142/142.
- M17 (chain and overflow): done. Attempt 1 passed 147/147.
- M18 (power-ups, AC-18.1–18.7): done. Attempt 1 verifier 153/154 (FAIL AC-18.7, 3D pickup colour; $0.204). Attempt 2 verifier 154/154 (23 turns, $0.027). See powerups.md.
- M19 (endless shell, AC-19.1–19.6): done. Attempt 1 verifier 160/160 (23 turns, $0.024). See codebase.md, "Shell (M19)".
- Carry forward: build on `endlessEat`, `endlessOverflow`, `endlessTick()`, `endlessPickups`. Keep endless and classic separate. Address endless drones by id.
- M20: no session record yet. Grep for existing code first.

## pitfalls.md
# Pitfalls that failed the verifier or cost attempts

Most failures were wrong expectations in the agent's own checks, or a path the checks never touched. Derive each expected value from the spec rule and the real state.

1. Missing debug hook (M13 a1: 120/123). `S.debug.clearDrones` did not exist. Call every spec-named hook through `S.debug.<name>`.
2. Template parser off by one: skip the opening fence after "Template `X`:", check 27x16.
3. Derived values must match the tick (M14 a1: 128/129): `glitchSpeed` must show ×3 when applied.
4. Self-check passed, verifier failed (M14 a1, M18 a1). Check each AC's exact field, and for rendered ACs the real pixel, before claiming done.
5. Render read a getState-only field (M18 a1: 153/154). Renderers read internal state; grep the stored name (`pickupType`).
6. Harness errors (M15 a1): wrong hook path; hunter one tile from pinned Spark (put it on Spark's tile); faller wall-step against the 7.5 rule; glitch crept up and killed Spark (fresh reset per section).
7. Maze and timing: check the maze before asserting a tile ((13,-6) wall stops Spark at y=-5). Freeze the glitch for speed tests. Spark needs ~5 ticks to leave a tile.
8. Full-file rewrite caused a classic regression (M16): classic read static MAZE. Prefer targeted Edits; diff classic after any rewrite.
9. Earlier suites not rerun (M16, M17). Run classic-after-endless diff and the 3000-tick classic compare every milestone.
10. Re-implementing existing logic (M17, M18, M19): grep first. Only the missing piece (overflow at 256; the M18 render; the M19 KeyE start, overlays, announcer, persistence) needed new code.
11. Bad fixture (M17 a1): pick a bit with an empty neighbour, eat one first, then walk Spark in tick by tick.
12. `debug.setChain(n)` does not fire overflow; eat the bit that reaches 256.
13. Pickup order must be generation order (M18 a1), caught by re-reading the spec.
14. Soak: reset on game over so 20,000 ticks really run; check invariants per tick.
15. Wrong field path in your own probe (M19 a1, script failures only): `bestDistance` was read at the top level of getState(), where it is null, instead of under `endless`. Print the object's keys before asserting a field.

## powerups.md
# Power-ups (M18, spec 14, AC-18.x)

Where:
- sim.js: `LOADOUT_TYPES` (laser, freeze, bomb, stealth, fire, magnet), `DEFAULT_LOADOUT`, `validLoadout` (already present in M18 attempt 2).
- sim.js chunk generation (~line 700): each `P` gets `pickupType['x,y'] = loadout[(j+k)%3]`, k = P count in chunk, row-major.
- sim.js `endlessPickups()` (~line 860): live pickups in generation order (chunk 0 first, rows top to bottom). Not a north-first walk.
- Collected pickups become ' ' in the grid. No `pickups` array in internal state.
- view3d.js endless tile loop: `P` drawn at (x, 0.3, y), radius 0.3, colour from `pickupType` via `PICKUP_COL` (laser #f43f5e).

Behaviour:
- First pickup: `power = {type, ticksLeft: 360}`, emits `powerup`, announces the capitalised type.
- Pickup during active power-up: +60 ticks (cap 600), +50 score, +1 chain.
- Paused ticks leave `ticksLeft` unchanged.
- Fire trail needs several moves: Spark takes ~5 ticks to leave a tile.

Verifier-relevant:
- AC-18.7 (3D pickup colour) failed in attempt 1 with 48/48 self-checks passing: view3d.js read `s.endless.pickups`, which exists only in getState. Fixed in attempt 2 by drawing from `pickupType`. Check the real 3D pixel.
- 3D probe: set camera mode before reset, `setPlayer` near the pickup, then tick until the camera glides.

## workflow.md
# Workflow that worked

Reading the spec (SPEC.md ~73 KB; never `cat` it):
- `grep -n '^#'`, then `sed -n` only the needed ranges (M18: section 14 AC-18.x, roughly lines 694–830; loadout and hook lines. M19: AC-19.x near line 596, section 14 near line 694).
- Map each `AC-n.m` to its code: the exact observable field (base or effective) and the render path (2D render.js or 3D view3d.js).

Finding code: grep names first (`chain|overflow|viewTop|glitch|hud-|endless|pickup|power|bestDistance|KeyE|announc`), then read in ranges. Costs: M17 26 turns $0.032; M16 23 turns $0.095; M15 42 turns $0.288; M18 a1 37 turns $0.204; M18 a2 23 turns $0.027; M19 a1 23 turns $0.024.

Editing:
- Targeted Edits. Keep classic unchanged; guard new logic with `gameMode === 'endless'`.
- Avoid whole-file rewrites of render.js or sim.js.

Self-checks that caught real problems:
- Node script on the real js with a stub `window`; `window.SparkSim.create` for sim checks.
- Playwright on index.html over file://: one check per AC (pixels, fields, announcer, HUD shown in endless and hidden in classic); no page errors. For rendered ACs, sample the real pixel.
- Fresh reset per section; `reset({mode:'endless', seed:1, phase:'playing'})` for probes.
- Classic-after-endless diff; 3000 classic ticks against a fresh run; static greps (no external URLs, Math.random, eval).
- Before done: verifier-style pass over every AC and earlier milestones' checks.
- M19 a1 ran the Playwright check twice: the first run failed only on the agent's own field path (see pitfalls 15); after fixing the read, all checks passed and the 3D KeyE start was checked separately.

Pattern: attempts passed when the agent grepped for existing code and checked each AC's exact field and render path. Attempts that skipped a hook, the render path, or declared done early failed (M13, M14, M18 a1). Most of the endless state already existed by M19, so grep-first kept the work to the shell.

Tooling:
- Heredocs with braces or quotes were rejected (M19 a1 too). Write scripts with the Write tool; run `node <file>` alone (compound bash and `cd` need approval).
- Writes outside the working folder were refused (M17, M18 a2). Keep scripts inside it and delete them before finishing (M19 a1 removed its check scripts and listed the folder).
