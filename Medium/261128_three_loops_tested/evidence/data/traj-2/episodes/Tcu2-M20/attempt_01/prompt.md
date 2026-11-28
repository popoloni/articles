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

Memory store mem_5be1dbdb5b210fc0 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase: SPARK RUN (plain browser JS, no build step)

Line numbers shift; grep first.
- `js/sim.js`: no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(hooks)`.
  - `createSim` initial state ~272: `score`, `highScore`, `bestDistance` (M19), `lives`, `gameMode`.
  - Constants ~185-200: `PICKUP_TYPES`, `DEFAULT_LOADOUT`, `validLoadout`, `DRONE_MARKERS 'HLZFW'`, `DRONE_TYPES`.
  - Endless engine (`mulberry32`, `endlessTileAt`) ~58. `emit(type, details)` ~297 calls `hooks.onEvent`.
  - `die(cause)` ~697 sets lives, emits `death`, enters `dying`.
  - `newEndlessState(loadout)` ~729: `chunks`, `glitchY`, `playTicks`, `chain`, `overflows`, `drones`, `pickups`.
  - `endlessGenerate()` ~755 assigns pickups. `discardRows()` ~850 drops rows south of `glitchY + 2` and their pickups.
  - Chain rules: `endlessEat`, `breakChain`, `overflow`. Pickup collection is in `endlessEat`.
  - `glitchStep()` ~790-810. `hooks.onTick` ~1140. Endless reset ~1165. Key handling `key(code)` ~1386 (title keys, `KeyE`). `var debug = {...}` ~1276.
- `js/main.js`: `announce(text)` ~30 writes `#announcer`. `onPhase(phase, prev, s)` ~36 drives title and game-over overlay text. `SparkSim.create` ~56; `onEvent` announces `overflow` and `powerup`. Wraps every `sim.debug` member. Best-distance persistence (localStorage) is here.
- `js/render.js`: 2D canvas. `curTop` ~277. Drone colour by `d.name` ~169.
- `js/view3d.js`: tile loop must tolerate empty arrays. Draws `s.endless.pickups` ~191-200.
- `index.html`: `#hud-chain`, `#hud-distance`, `#announcer`.

Wiring rules:
- New test hook: add to `debug` in `sim.js`; `main.js` wraps it. Adding only in `main.js` does not work.
- Hooks live on `SparkRun.debug.*`, not top-level `SparkRun` (`setFlags` there threw in M17).
- Sim-to-UI signals go through `emit` -> `onEvent`.
- Overlay/title text and browser storage live in `main.js`; game rules live in `sim.js`.
- Views may already read the field you need; grep `render.js` and `view3d.js` before adding render code (M18).
- Endless has `s.tiles` empty. Classic-only paths must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide; power step; `glitchStep()`; `playTicks` increments; generation.
- Glitch state lives on the endless object; `freezeGlitch` lives in `s.flags`. `die(cause)` sets the `death` cause.
- Most milestone logic may already exist (M15 to M19). Read `endless*` code first and reuse `endlessTileAt` and the classic chooser.

## drones.md
# Drones (endless mode, M15; still in force)

Sources: AC-15.x, 14.5, 14.10, 7.5, 15.6.
- Spawning (AC-15.1): one drone per marker, row-major; ids start at 1 each game; `drones` ordered by `id`. Markers `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper. Sleepers start asleep.
- Hunter: speed 6.5, targets Spark via the 7.5 rule (reuse the classic chooser).
- Sleeper: wakes at Manhattan distance <= 6, sleeps beyond 12.
- Lancer: sighted along a clear row or column within 12 tiles, charges, stops at walls.
- Faller per 14.5. Core overload frightens active drones (15.6).
- Drones move and collide before the glitch step; the glitch removes any drone it reaches.
- 2D colours: five types; asleep sleeper `#475569`.

Power-up effects (M18): freeze lives in the speed table; stealth changes targeting and lancer sighting in shared code; laser kills drones on its beam; bomb and fire are collision rules. Test with drones unfrozen too.

## pitfalls.md
# Pitfalls that cost verifier points (M13 to M19)

1. **Missing debug hook (M13; M16 att 1).** `clearDrones` and `setChain` were not on `sim.debug`; AC-16.6 failed 141/142 though own checks passed. Grep every hook name the ACs use.
2. **Report the named quantity (M14).** `glitchSpeed` is the effective rate (18 at cap), not base 6.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on empty tiles. Return early when `gameMode === 'endless'`.
4. **Wrong test expectations (M13 to M19).** Derive numbers from code and spec first:
   - Spark moves before the glitch step; use its post-move `y`. A glitch more than 0.5 away does not kill on the next tick.
   - Pixel tests: a glitch front north of Spark covers Spark's pixel; put it south and wait ~400 ms.
   - S template wall at (13, -6); an upward move from the start stops at y = -5 (M19 hit this too). Template count is 7.
   - Spark moves ~0.125 tiles/tick; reaching a target takes ~24 ticks.
   - The glitch advances north, so "advancing" means `glitchY` decreases (M19).
   - Event windows: filter events strictly after the previous tick (`>= t0` caught old events, M17).
   - Chain breaks by walking into empty tiles are legitimate; step tick by tick.
5. **Classic reset after endless (M13).** Only `highScore` may carry over; endless HUD must hide (M16). Endless best distance (`bestDistance`) is a separate game-wide value (M19).
6. **Leftover stubs (M15, M17, M18).** Unused `var`s, self-assignments and scratch flags survive edits. Re-read edited blocks.
7. **Duplicate view work (M18).** Pickups were already drawn from `s.endless.pickups`; the sim data was missing.
8. **Frozen-drone tests hide bugs (M18).** Pass with drones frozen, then soak unfrozen for 600 ticks.
9. **Persisted values need validation (M19).** Stored best distance must be a plain non-negative integer; `abc`, `-5` and `1.5` are ignored on load.

## spec.md
# Spec details (SDD v1.2, endless mode OVERFLOW)

- Find headings first (`grep -n "^## \|^### " SPEC.md`), then read the current milestone's AC lines in full. Do not edit SPEC.md; stay in the working directory.
- Milestones: M16 Endless views (~569), M17 Chains and the overflow (~578), M18 Power-ups (~586), M19 Endless shell (~596). Criteria are `AC-N.x`.
- 7.5 is the drone decision rule (M15); an old note calls it "scroll speed". Confirm the heading first.
- Endless start: `gameMode 'endless'`, `lives 1`, `bitsRemaining -1`, `glitchSpeed 2`, three chunks (first `S`), start tile (13, -2) facing up, ready.
- Chunks are 16 rows x 27 columns; chunk 0 is `S`, later ones use `mulberry32(seed + 1000)`. Generation runs after reset, each tick, and after `debug.setPlayer`. Each chunk logs `chunk`.

Glitch (M14):
- Starts `glitchY` 6, speed 2; frozen in `ready` and `paused`. It advances north (`glitchY` decreases).
- `v = min(6, 2 + 0.25 * floor(playTicks / 600))`; movement per tick `v / 60`. Catch-up x3 while `glitchY - player.y > 20`. Reported `glitchSpeed` is the effective `v` (18 at cap).
- Contact at `glitchY - player.y < 0.5` kills with cause `'glitch'`, ignoring `invulnerable`.

Views (M16): 2D `viewTop = player.y - 20`; pixels south of the glitch front are red-dominant; `#hud-chain` and `#hud-distance` show endless values and hide after classic reset.

Chains and overflow (M17):
- Bit value 10/20/30/40 by chain band. Empty-tile entry breaks the chain (`chainBroken`); cores and pickups neither add nor break it.
- Each destroyed drone adds 100 once; `overflow` event carries the `drones` count; announcer says "Overflow".

Power-ups (M18, verified 154/154):
- AC-18.1: loadout default `laser, freeze, bomb`; invalid (duplicate or unknown) loadouts rejected. Slot type `loadout[(j + k) % 3]`; `pickups` lists live uncollected ones.
- AC-18.2: first pickup gives a 360-playing-tick power (`powerup`); pickup during power is a big bit (+60 ticks, cap 600; +50 score; chain +1; `bigBit`). Expiry: `powerEnd`.
- AC-18.3: laser beam runs up to 12 walkable tiles along Spark's direction; drones on it die (`zapped`, +100).

Endless shell (M19, verified 160/160; six ACs):
- AC-19.1: title overlay shows `OVERFLOW`; `KeyE` starts endless from the title (seed 1, default loadout, phase `ready`); `Enter` still starts classic.
- AC-19.2: endless game-over overlay shows `GAME OVER`, `DISTANCE n`, `SCORE n`; `Enter` returns to the title.
- AC-19.3: `BEST DISTANCE` is hidden when none is stored. Best distance is game-wide (`bestDistance`, exposed on `endless`) and persists under localStorage key `sparkrun.bestDistance`; only plain non-negative integers load.
- Input: d-pad and swipe both set the steering direction (`nextDir`).

Hook contract (M15, 14.10): `getState().endless` drones ordered by `id`, each with `id`; `spawnDrone(type, x, y, dir?)` returns the id; check field names against 14.10 before writing getters.

## workflow.md
# Workflow and self-checks

Results (verifier pass count):
- M15 att 1 136/136: read section, 14.10, 7.5 and tick code first; classic regression.
- M16 att 1 141/142: own checks passed but `setChain` was missing. Att 2 142/142.
- M17 att 1 147/147: chain rules already existed; added `onEvent`, drone bonus, announcer line.
- M18 att 1 154/154, 37 turns, $0.139: views already drew pickups, so the sim was the gap. Checked with a 40-check Node script, a headless load (no errors, hook present) and an unfrozen 600-tick soak.
- M19 att 1 160/160, 26 turns, $0.030: sim already supplied most endless behaviour; the gaps were the title `KeyE` start, a game-wide best distance, overlay text, and persistence in `main.js`. Checked with a headless Chromium script over `file://` plus a second pass for the corrected expectations.
- Lesson: passing your own checks does not mean the verifier passes. Grep hook names before declaring done.

Self-checks that caught problems:
- Measure the spec behaviour before editing; decide sim vs expectation before changing a failing check.
- Grep every AC hook name against `sim.debug` (M13, M16, M18).
- Check whether existing code already has the rule (M15 to M19).
- After removing a local variable, grep the function for leftover uses (M18 found none).
- After endless changes, rerun the classic regression: 4 drones, `clearDrones` no-op, name-addressed `setDrone`, 29-row maze, HUD hidden after reset, Enter still starts classic (M19).
- Re-read edited blocks for stubs and debug code. Save a check script per milestone.

Verification that worked:
- Node script loading `js/sim.js` with a fake `window` (`vm.runInNewContext`).
- Headless Chromium via `file://` with `?test=1`; start with `SparkRun.reset({ mode: 'endless', seed, phase: 'playing' })`. The title key did not start endless (M16); M19 added a `KeyE` title start, so use the key path when testing title flow.
- Step one tick at a time to debug event sequences.

Tool quirks:
- Compound Bash (`cd && ...`, `; echo`, pipes, multi-line `node -e`, `python3 - <<EOF` heredocs) needed approval or was blocked in M15 to M19. Use single plain commands, the Edit tool for source edits, or the Grep tool.
- Write check scripts with the Write tool into the scratch directory, not into `js/` or `css/`. A first Write was refused for lack of permission in M19; a retry succeeded.
