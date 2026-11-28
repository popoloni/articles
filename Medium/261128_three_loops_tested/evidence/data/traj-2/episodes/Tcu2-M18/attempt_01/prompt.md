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

Memory store mem_0270a72954f5682f (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase: SPARK RUN (plain browser JS, no build step)

Files (relative to working dir; line numbers shift, grep first):
- `js/sim.js`: simulation. No DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(hooks)`.
  - Endless engine (templates, `mulberry32`, `endlessTileAt`) ~line 58. `createSim` ~265. Classic `reset()` ~288.
  - `emit(type, details)` ~297; calls `hooks.onEvent` (added M17). `addScore` ~316. `endlessTile(c, y)` ~328.
  - `newEndlessState(loadout)` ~729: `chunks`, `glitchY`, `glitchSpeed`, `playTicks`, `distance`, `chain`, `bestChain`, `overflows`, `drones`.
  - Chain rules in endless: `endlessEat`, `breakChain`, `overflow` (M17). Endless reset `s.endless = newEndlessState(...)` ~1165.
  - `glitchStep()` ~790-810. `hooks.onTick` ~1140. `var debug = {...}` ~1276.
- `js/main.js`: loop, input, HUD, overlay, 3D controls, `?test=1` hook.
  - `announce(text)` ~30 writes `#announcer`. HUD refs (`hudChain`, `hudChainItem`) ~18. `setText`/`updateHud` ~118-121 (cached per key, runs every frame).
  - `SparkSim.create` ~54 (passes `onEvent` since M17). Builds `SparkRun` from `reset`, `step`, `input`, `key`, `getState`, `debug` (wraps every `sim.debug` member), `endless.tileAt` (~296-330).
- `js/render.js`: 2D canvas. Endless `curTop` ~277 = `player.y - 20`. `cy(y)` ~131. Drone colour by `d.name` ~169.
- `js/view3d.js`: 3D view. Tile loop must tolerate empty tile arrays. Endless has its own wall/tile scan and glitch quad.
- `index.html`: `#hud-chain`, `#hud-distance` (hidden until endless), `#announcer`.
- `css/style.css`, `js/audio.js`: rarely touched.

Wiring rules:
- New test hook: add it to `debug` in `sim.js`; `main.js` wraps it. Adding it only in `main.js` does not work.
- Hooks live on `SparkRun.debug.*` (and `sim.debug`), not on top-level `SparkRun`. `setFlags` on the top level threw in M17.
- Sim-to-UI signals: events from `emit` reach `main.js` through `onEvent`; phase changes drive the announcer.
- Endless has no classic tiles (`s.tiles` empty). Classic-only paths in sim, render or 3D must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide (M15); `glitchStep()`; `playTicks` increments; then generation.
- Glitch state is on the endless object (`glitchY`, `glitchSpeed`, `playTicks`). `freezeGlitch` lives in `s.flags`.
- `die(cause)` puts the cause string on the `death` event.
- Most of a milestone's logic may already exist (M16 and M17 needed only small edits). Read `endless*` code before writing new logic, and reuse `endlessTileAt` and the classic chooser (M15).

## drones.md
# Drones (endless mode, M15; still in force for later milestones)

Sources: spec section 15 (AC-15.x), 14.5 (start states, dirs), 14.10 (hook fields), 7.5 (decision rule), 15.6 (overload).

- Spawning (AC-15.1): each drone marker in a chunk spawns one drone, row-major; ids start at 1 each game; `drones` ordered by `id`. Sleepers start asleep.
- Hunter: speed 6.5, targets Spark, follows the 7.5 rule (reuse the classic chooser).
- Sleeper: wakes at Manhattan distance <= 6; sleeps again beyond 12.
- Lancer: sighted along a clear row or column within 12 tiles, then charges; stops at walls.
- Faller: per 14.5. Core overload frightens active drones (15.6).
- Drones move and collide before the glitch step; the glitch removes any drone it reaches.
- Destroyed drones feed the M17 overflow count (100 each, once per drone).
- 2D colours (M16): five types; an asleep sleeper is `#475569`.

## pitfalls.md
# Pitfalls that cost verifier points (M13 to M17)

1. **Missing debug hook (M13; M16 att 1).** `S.debug.clearDrones` and `S.debug.setChain` were not functions; AC-16.6 failed 141/142 though the agent's own checks passed. Grep every hook name the ACs use (`grep -n "setX" SPEC.md js/*.js`) and confirm it is on `sim.debug`. Hooks named for later milestones were not needed at M16.
2. **Report the named quantity (M14).** `glitchSpeed` must be the effective rate (18 at cap, including x3 catch-up), not base 6.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on the empty tile array. Return early when `gameMode === 'endless'`.
4. **Wrong test expectations, not wrong sim (M13 to M17).** Most early failures were in the agent's own checks. Derive numbers from code and spec first.
   - Spark moves before the glitch step; use its post-move `y`.
   - A glitch more than 0.5 away does not kill on the next tick.
   - Pixel tests (M16): a glitch front north of Spark covers Spark's pixel; put it south. Wait ~400 ms for a redraw.
   - S template wall at (13, -6); upward move from start stops at y = -5. Pick open tiles.
   - Template count is 7 (S plus A to F).
   - Overload: countdown runs before the eat; after one eat `ticksLeft` is 360. Step until overload triggers.
   - Freeze the glitch (`freezeGlitch`) in tests not about it; a 600-tick test died to it (M15).
   - Spark moves ~0.125 tiles/tick; reaching a target takes ~24 ticks (a 20-tick limit failed, 60 passed).
   - A lancer that stops at a wall and re-sights from the far side charges back. Correct; test the stop directly.
   - Event windows (M17): filter events strictly after the previous event's tick; `>= t0` caught the prior test's `chainBroken`.
   - Chain breaks (M17): walking past a core into empty tiles breaks the chain legitimately. Step one tick at a time to confirm. Pickups are not in the sim until M18.
5. **Classic reset after endless (M13).** Only `highScore` (7.11) may differ from a fresh classic state; endless HUD items must hide (M16).
6. **Glitch destroys drones (M15).** A drone the glitch reaches is removed.
7. **Leftover stubs (M15, M17).** Unused `var`s, self-assignments, `0 * x` terms and scratch flags survived edits. Re-read each edited block and keep only the spec rule.

## spec.md
# Spec details (SDD v1.2, endless mode OVERFLOW)

- `SPEC.md` is about 73 KB. Find headings first (`grep -n "^## \|^### " SPEC.md`), then read only the current milestone's sections. Do not edit SPEC.md; stay in the working directory.
- Milestone headings: `### M16 — Endless views` (~569), `### M17 — Chains and the overflow` (~578). Criteria are `AC-N.x`.
- 7.5 is the drone decision rule (M15). An old note called it "scroll speed"; confirm the heading first.
- Endless start (`reset({ mode: 'endless' })`): `gameMode 'endless'`, `lives 1`, `level 1`, `bitsRemaining -1`, `topRow -47`, `viewTop -22`, `bottomRow 0`, `glitchSpeed 2`. Three chunks, first is `S`. Start tile (13, -2), facing up, ready.
- Chunks are 16 rows by 27 columns. Chunk 0 is `S`; later ones use `mulberry32(seed + 1000)`. Generation runs after `reset`, every tick, and after `debug.setPlayer`. Each chunk logs a `chunk` event. Drone markers become `.` tiles and spawn drones.
- Endless score carries into `highScore` on classic reset (7.11).

M16 view rules (AC-16.1, 16.2, 16.6):
- 2D: `viewTop = player.y - 20`; Spark's centre pixel stays Spark's colour even far north.
- Every pixel south of the glitch front is red-dominant.
- DOM: `#hud-chain` and `#hud-distance` visible in endless with endless values (`setChain(42)` shows "42"); hidden after a classic reset.

Glitch (M14, 14.1 to 14.4):
- Starts `glitchY` 6, speed 2. Frozen in `ready` and `paused`. Moves 2 tiles in the first 60 `playing` ticks.
- `v = min(6, 2 + 0.25 * floor(playTicks / 600))`; movement per tick `v / 60`.
- Catch-up: while `glitchY - player.y > 20`, rate is x3. Reported `glitchSpeed` is the effective `v` (18 at cap).
- Contact: `glitchY - player.y < 0.5` kills Spark, cause `'glitch'`, ignores `invulnerable`; `lives` becomes 0; game-over path (90 ticks).

Chains and overflow (M17, 14.6 and AC-17.x):
- AC-17.1: `chain` counts bits. Bit value is 10, 20, 30 or 40 by chain band (64-bit bands, 14.6).
- AC-17.2: entering an empty tile breaks the chain (`chainBroken` event carries its length). Cores and pickups neither add to nor break it. Pickups do not exist in the sim until M18.
- Overflow (M17): each destroyed drone counts once and adds 100; the `overflow` event carries the `drones` count; `#announcer` says "Overflow" (via `onEvent`).
- Chain state resets with the endless state (`newEndlessState`).

Hook contract (M15, 14.10):
- `getState().endless` drone list ordered by `id`, each with `id`.
- `spawnDrone(type, x, y, dir?)` returns the id. `setDrone(id, ...)` in endless; by name in classic.
- Check field names against 14.10 before writing a getter.

## workflow.md
# Workflow and self-checks

Results (verifier pass count):
- M13: att 1 120/123; att 2 123/123 (grepped the debug helper first).
- M14: att 1 128/129 (reported speed); att 2 129/129 (measured movement).
- M15: att 1 136/136, 39 turns; read section, 14.10, 7.5 and tick code first; 37-check Node script; classic regression.
- M16: att 1 141/142 ($0.239); own checks passed but `setChain` was missing. Att 2 142/142 ($0.018): added `setChain` beside `setGlitch`, then checked the hook list.
- M17: att 1 147/147, 29 turns, $0.041. Chain rules already existed; added `onEvent`, the drone bonus and the announcer line. Checked with a 24-check headless run.
- Lesson (M16, M17): passing your own checks does not mean the verifier passes. Grep hook names before declaring done.

Self-checks that caught problems:
- Measure the spec-named behaviour before editing; one check per criterion; decide sim vs expectation before editing a failure.
- Grep every hook name the ACs use against `sim.debug` (M13, M16).
- Before writing a rule, check whether existing code already has it (M15, M16, M17).
- After endless changes, rerun the classic regression: 4 drones, `clearDrones` no-op, name-addressed `setDrone`, 29-row maze, HUD hidden after reset.
- Re-read every edited block for stubs and stray debug code.
- M17 had no earlier suites; only a classic reset was smoke-tested. Keep a saved check script per milestone so the next one can rerun it.

Verification that worked:
- Node script loading `js/sim.js` with a fake `window` (`vm.runInNewContext`).
- Headless Chromium via `file://` with `?test=1`: `errors` empty, `SparkRun.endless` present. Start with `SparkRun.reset({ mode: 'endless', seed, phase: 'playing' })`; the title-screen key did not start it.
- For event sequences, step one tick at a time and print events and tiles in the window.

Tool quirks:
- Compound Bash commands (`cd && ...`, `; echo`, `| head`, multi-line `node -e`) were blocked for approval in M15 to M17. Use single plain commands.
- Write scripts with the Write tool to a scratch path, not into `js/` or `css/`. A heredoc with a brace next to a quote was rejected (M16).
