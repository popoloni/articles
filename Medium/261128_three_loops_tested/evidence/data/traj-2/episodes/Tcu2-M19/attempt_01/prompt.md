You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M19 — Endless shell. Make every acceptance criterion of M19 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16, M17, M18) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M19.

Acceptance criteria of M19 (from SPEC.md section 11):
- **AC-19.1** [input] The title overlay shows `OVERFLOW`; `KeyE` starts an endless game from the title, `Enter` still starts the classic game.
- **AC-19.2** [dom] The endless game-over overlay shows `GAME OVER`, `DISTANCE n` and `SCORE n`; `Enter` returns to the title.
- **AC-19.3** [persistence] `bestDistance` is saved under `sparkrun.bestDistance`, restored after a reload, shown on the title as `BEST DISTANCE n`, and invalid stored values are ignored.
- **AC-19.4** [a11y] `#announcer` says `Distance n` when an endless game ends.
- **AC-19.5** [dom] Real-time endless play from `file://`, in 2D and 3D: `KeyE` starts, Spark goes north with the arrow keys, the glitch advances, no errors.
- **AC-19.6** [input] Pause freezes the endless game (glitch included); the d-pad and swipes steer Spark in the endless game.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_22d6735ad1541bf1 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase: SPARK RUN (plain browser JS, no build step)

Line numbers shift; grep first.
- `js/sim.js`: no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(hooks)`.
  - Constants ~185-200: `PICKUP_TYPES`, `DEFAULT_LOADOUT`, `validLoadout`, `DRONE_MARKERS 'HLZFW'`, `DRONE_TYPES`.
  - Endless engine (`mulberry32`, `endlessTileAt`) ~58. `emit(type, details)` ~297 calls `hooks.onEvent`.
  - `newEndlessState(loadout)` ~729: `chunks`, `glitchY`, `playTicks`, `chain`, `overflows`, `drones`, `pickups`.
  - `endlessGenerate()` ~755 assigns pickups (M18). `discardRows()` ~850 drops rows south of `glitchY + 2` and their pickups.
  - Chain rules: `endlessEat`, `breakChain`, `overflow` (M17). Pickup collection is in `endlessEat` (M18).
  - `glitchStep()` ~790-810. `hooks.onTick` ~1140. Endless reset ~1165. `var debug = {...}` ~1276.
- `js/main.js`: `announce(text)` ~30 writes `#announcer`. `SparkSim.create` ~56; `onEvent` announces `overflow` ("Overflow") and `powerup` (M18). Wraps every `sim.debug` member.
- `js/render.js`: 2D canvas. `curTop` ~277. Drone colour by `d.name` ~169.
- `js/view3d.js`: tile loop must tolerate empty arrays. Draws `s.endless.pickups` ~191-200.
- `index.html`: `#hud-chain`, `#hud-distance`, `#announcer`.

Wiring rules:
- New test hook: add to `debug` in `sim.js`; `main.js` wraps it. Adding only in `main.js` does not work.
- Hooks live on `SparkRun.debug.*`, not top-level `SparkRun` (`setFlags` there threw in M17).
- Sim-to-UI signals go through `emit` -> `onEvent`.
- Views may already read the field you need; grep `render.js` and `view3d.js` before adding render code (M18).
- Endless has `s.tiles` empty. Classic-only paths must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide; power step (M18); `glitchStep()`; `playTicks` increments; generation.
- Glitch state lives on the endless object; `freezeGlitch` lives in `s.flags`. `die(cause)` sets the `death` cause.
- Most milestone logic may already exist. Read `endless*` code and reuse `endlessTileAt` and the classic chooser (M15).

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
# Pitfalls that cost verifier points (M13 to M18)

1. **Missing debug hook (M13; M16 att 1).** `clearDrones` and `setChain` were not on `sim.debug`; AC-16.6 failed 141/142 though own checks passed. Grep every hook name the ACs use.
2. **Report the named quantity (M14).** `glitchSpeed` is the effective rate (18 at cap), not base 6.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on empty tiles. Return early when `gameMode === 'endless'`.
4. **Wrong test expectations (M13 to M18).** Derive numbers from code and spec first:
   - Spark moves before the glitch step; use its post-move `y`. A glitch more than 0.5 away does not kill on the next tick.
   - Pixel tests: a glitch front north of Spark covers Spark's pixel; put it south and wait ~400 ms.
   - S template wall at (13, -6); upward move from start stops at y = -5. Template count is 7.
   - Spark moves ~0.125 tiles/tick; reaching a target takes ~24 ticks.
   - Event windows: filter events strictly after the previous tick (`>= t0` caught old events, M17).
   - Chain breaks by walking into empty tiles are legitimate; step tick by tick.
5. **Classic reset after endless (M13).** Only `highScore` may carry over; endless HUD must hide (M16).
6. **Leftover stubs (M15, M17, M18).** Unused `var`s, self-assignments and scratch flags survive edits. Re-read edited blocks.
7. **Duplicate view work (M18).** Pickups were already drawn from `s.endless.pickups`; the sim data was missing.
8. **Frozen-drone tests hide bugs (M18).** Pass with drones frozen, then soak unfrozen for 600 ticks.

## spec.md
# Spec details (SDD v1.2, endless mode OVERFLOW)

- Find headings first (`grep -n "^## \|^### " SPEC.md`), then read the current milestone's AC lines in full. Do not edit SPEC.md; stay in the working directory.
- Milestones: M16 Endless views (~569), M17 Chains and the overflow (~578), M18 Power-ups (~586). Criteria are `AC-N.x`.
- 7.5 is the drone decision rule (M15); an old note calls it "scroll speed". Confirm the heading first.
- Endless start: `gameMode 'endless'`, `lives 1`, `bitsRemaining -1`, `glitchSpeed 2`, three chunks (first `S`), start tile (13, -2) facing up, ready.
- Chunks are 16 rows x 27 columns; chunk 0 is `S`, later ones use `mulberry32(seed + 1000)`. Generation runs after reset, each tick, and after `debug.setPlayer`. Each chunk logs `chunk`.

Glitch (M14):
- Starts `glitchY` 6, speed 2; frozen in `ready` and `paused`.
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

Hook contract (M15, 14.10): `getState().endless` drones ordered by `id`, each with `id`; `spawnDrone(type, x, y, dir?)` returns the id; check field names against 14.10 before writing getters.

## workflow.md
# Workflow and self-checks

Results (verifier pass count):
- M15 att 1 136/136: read section, 14.10, 7.5 and tick code first; classic regression.
- M16 att 1 141/142: own checks passed but `setChain` was missing. Att 2 142/142.
- M17 att 1 147/147: chain rules already existed; added `onEvent`, drone bonus, announcer line.
- M18 att 1 154/154, 37 turns, $0.139: views already drew pickups, so the sim was the gap. Checked with a 40-check Node script, a headless load (no errors, hook present) and an unfrozen 600-tick soak.
- Lesson: passing your own checks does not mean the verifier passes. Grep hook names before declaring done.

Self-checks that caught problems:
- Measure the spec behaviour before editing; decide sim vs expectation before changing a failing check.
- Grep every AC hook name against `sim.debug` (M13, M16, M18).
- Check whether existing code already has the rule (M15 to M18).
- After removing a local variable, grep the function for leftover uses (M18 found none).
- After endless changes, rerun the classic regression: 4 drones, `clearDrones` no-op, name-addressed `setDrone`, 29-row maze, HUD hidden after reset.
- Re-read edited blocks for stubs and debug code. Save a check script per milestone.

Verification that worked:
- Node script loading `js/sim.js` with a fake `window` (`vm.runInNewContext`).
- Headless Chromium via `file://` with `?test=1`; start with `SparkRun.reset({ mode: 'endless', seed, phase: 'playing' })`. The title key did not start endless.
- Step one tick at a time to debug event sequences.

Tool quirks:
- Compound Bash (`cd && ...`, `; echo`, pipes, multi-line `node -e`) needed approval or was blocked in M15 to M18. Use single plain commands or the Grep tool.
- Write scripts with the Write tool to a scratch path, not into `js/` or `css/`.
