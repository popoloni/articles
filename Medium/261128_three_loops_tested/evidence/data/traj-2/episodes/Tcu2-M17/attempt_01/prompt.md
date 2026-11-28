You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M17 — Chains and the overflow. Make every acceptance criterion of M17 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14, M15, M16) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M17.

Acceptance criteria of M17 (from SPEC.md section 11):
- **AC-17.1** [scoring] `chain` counts bits; bit values are 10, 20, 30 and 40 by chain band, as in 14.6.
- **AC-17.2** [scoring] Entering an empty tile breaks the chain (`chainBroken` with its length); cores and pickups neither add to nor break it.
- **AC-17.3** [scoring] Reaching 256 triggers the overflow: every drone destroyed for +100 each, `overflows` +1, chain back to 0, event `overflow`.
- **AC-17.4** [scoring] `bestChain` keeps the longest chain of the game; a new game starts with `chain` and `bestChain` 0.
- **AC-17.5** [a11y] `#announcer` says `Overflow`, and `#hud-chain` follows `chain`.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_ec2a8a50fe646ba8 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase: SPARK RUN (plain browser JS, no build step)

Files (relative to working dir):
- `js/sim.js`: simulation; no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(...)`. `MAZE` near top. Endless engine (templates, `mulberry32`, `endlessTileAt`) ~line 58. `createSim(hooks)` ~line 265 holds state (`gameMode`, `endless`, `tiles`, `flags`, `drones`). Classic `reset()` ~line 288. Endless reset ~line 714-720. `hooks.onTick` ~line 1140. `var debug = {...}` ~line 1276 (line numbers shift).
- `debug` members: `setPlayer` ~1277, `setDrone` ~1291 (classic by name, endless by id), `setGlitch` ~1351, `spawnDrone`, `setMode`, `clearDrones`, `eatBits`, `setScore`, `setFlags`, `setChain` (M16), `kill`.
- `js/main.js`: loop, input, HUD, overlay, 3D controls, test hook (`?test=1`). Calls `SparkSim.create` ~line 54. Builds `SparkRun.debug` by wrapping every member of `sim.debug`. `SparkRun.endless.tileAt` ~line 298.
- `js/render.js`: 2D canvas. Endless view top (`curTop`) ~line 277 is `player.y - 20`. `cy(y)` ~line 131 maps world rows to pixels. Drone colour by `d.name` ~line 169.
- `js/view3d.js`: 3D view. Tile loop must tolerate empty tile arrays. Endless has its own wall/tile scan and glitch quad; Spark is not drawn in the `first` camera (M16).
- `index.html`: HUD items `#hud-chain` and `#hud-distance` (M16), hidden until endless.
- `css/style.css`, `js/audio.js`: rarely touched.

Wiring rules:
- New test hook: add it to `debug` in `sim.js`. `main.js` wraps it automatically; adding it only in `main.js` does not work.
- State setters also go on `sim.debug`. `freezeGlitch` lives in `s.flags`.
- Endless has no classic tiles (`s.tiles` empty). Classic-only paths in sim, render or 3D must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide (M15); `glitchStep()` ~line 790-810; `playTicks` increments; then generation.
- Glitch state is on the endless object (`glitchY`, `glitchSpeed`, `playTicks`). `glitchSpeed` is the effective rate including catch-up.
- `die(cause)` puts the cause string on the `death` event.
- M16 needed no sim logic change beyond the hook; the endless state and `endlessTileAt` were already exposed.

## drones.md
# Drones (endless mode, M15)

Sources: spec section 15 (AC-15.x), 14.5 (start states, dirs), 14.10 (hook fields), 7.5 (decision rule), 15.6 (overload).

- Spawning (AC-15.1): each drone marker in a chunk spawns one drone, row-major; ids start at 1 each game; `drones` ordered by `id`. Sleepers start asleep.
- Hunter: speed 6.5, targets Spark, 7.5 rule.
- Sleeper: wakes at Manhattan distance <= 6; sleeps again beyond 12.
- Lancer: sighted along a clear row or column within 12 tiles, then charges; stops at walls.
- Faller: per 14.5. Core overload frightens active drones (15.6).
- Drones move and collide before the glitch step; the glitch removes any drone it reaches.
- 2D colours (M16): five types; an asleep sleeper is `#475569`.

## pitfalls.md
# Pitfalls that cost verifier points (M13 to M16)

1. **Missing debug hook crashes criteria (M13; repeated M16).** M13: `S.debug.clearDrones is not a function`. M16 att 1: `S.debug.setChain is not a function`, AC-16.6 failed 141/142 although its own checks passed. Before finishing, grep every hook name the ACs use (`grep -n "setX" SPEC.md js/*.js`) and confirm it is on `sim.debug`. Hooks from 14.10 for later milestones (`givePower`, not yet in code at M16) were not needed; M16 passed 142/142 without them.
2. **Reported value must match the named quantity (M14).** `glitchSpeed` reported base 6 during catch-up; spec `v` includes x3, so 18 was expected. Report the effective rate.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on the empty tile array. Return early when `gameMode === 'endless'`.
4. **Test expectations were wrong, not the sim (M13 to M16).** Derive numbers from the code first.
   - Spark moves before the glitch step; use Spark's post-move `y`.
   - A glitch more than 0.5 away does not kill on the next tick.
   - Pixel tests (M16): a glitch front north of Spark covers Spark's pixel; put it south. Canvas redraws on animation frames; wait ~400 ms before sampling.
   - S template wall at (13, -6); upward move from start stops at y = -5. Pick open tiles.
   - Template count is 7 (S plus A to F).
   - Overload: countdown runs before the eat, so after one eat `ticksLeft` is 360. Spark on the core tile never triggers overload in a short run; step until it does.
   - Freeze the glitch (`freezeGlitch`) in tests not about it; a 600-tick sweeper test died to it (M15).
   - Spark moves ~0.125 tiles/tick (M15): reaching a target takes ~24 ticks; a 20-tick limit failed, 60 passed.
   - A lancer that stops at a wall and re-sights from the far side charges back. That is correct; test the stop directly.
5. **Classic reset after endless (M13).** Only `highScore` (7.11) may differ from a fresh classic state; HUD endless items must hide (M16).
6. **Glitch destroys drones (M15).** A drone the glitch reaches is removed.
7. **Leftover stubs (M15).** A faller block kept an unused `var` and a self-assignment. Re-read each edited block; replace stubs with the exact spec rule.

## spec.md
# Spec details (SDD v1.2, endless mode OVERFLOW; sections 14, 15, 16, 7.5, 6)

- `SPEC.md` is about 73 KB. Find headings first (`grep -n "^## \|^### " SPEC.md`), then read only the current milestone's sections. Line numbers shift. M16 is `### M16 — Endless views` (near line 569, criteria AC-16.x). Do not edit SPEC.md; stay in the working directory.
- 7.5 is the drone decision rule (M15). An older note called it "7.5 tiles/s scroll speed"; no attempt verified that, so confirm the heading first.
- Endless start (`reset({ mode: 'endless' })`): `gameMode 'endless'`, `lives 1`, `level 1`, `bitsRemaining -1`; 14.10 `endless` fields at start values. `topRow -47`, `viewTop -22`, `bottomRow 0`, `glitchSpeed 2`. Three chunks, first is `S`. Start tile (13, -2), facing up, ready.
- Chunks: 16 rows by 27 columns; chunk 0 is `S`, later ones from `mulberry32(seed + 1000)`. Generation runs after `reset`, every tick, and `debug.setPlayer`. Each chunk logs a `chunk` event.
- Drone markers in templates become `.` tiles and spawn drones (M15). Endless score carries into `highScore` on classic reset (7.11).

M16 view rules (AC-16.1, 16.2, 16.6):
- 2D: `viewTop = player.y - 20`; Spark's centre pixel is Spark's colour even after Spark moves far north.
- Bits drawn at their tiles; every pixel south of the glitch front is red-dominant.
- DOM: `#hud-chain` and `#hud-distance` visible in endless with endless values (`setChain(42)` shows "42"); hidden after a classic reset.

Glitch (M14, 14.1 to 14.4):
- Starts `glitchY` 6, speed 2. Frozen in `ready` and `paused`. Moves 2 tiles in the first 60 `playing` ticks.
- `v = min(6, 2 + 0.25 * floor(playTicks / 600))`; movement per tick `v / 60`.
- Catch-up: while `glitchY - player.y > 20`, the rate is x3; reported `glitchSpeed` is that effective `v` (18 at cap).
- Contact: `glitchY - player.y < 0.5` kills Spark, cause `'glitch'`, ignores `invulnerable`; `lives` becomes 0; game-over path (90 ticks).

Hook contract (M15, 14.10):
- `getState().endless` drone list ordered by `id`, each with `id`.
- `spawnDrone(type, x, y, dir?)` returns the id. `setDrone(id, ...)` in endless; by name in classic.
- Check field names against 14.10 before writing a getter.

## workflow.md
# Workflow and self-checks

Results:
- M13: att 1 120/123; att 2 123/123 (grepped the named debug helper first).
- M14: att 1 128/129 (reported speed); att 2 129/129 (measured movement, changed one thing).
- M15: att 1 136/136, 39 turns. Read section, 14.10, 7.5, tick code first; one Node script of 37 checks; classic regression; headless check.
- M16: att 1 141/142, 31 turns, $0.239. Own headless checks all passed, but `S.debug.setChain` was missing, so AC-16.6 failed. Att 2 142/142, 21 turns, $0.018. Started from code that already had most of M16; added `setChain` next to `setGlitch`, then checked the hook list.
- Lesson: att 1 skipped the hook-name grep. Passing your own checks does not mean the verifier passes. Grep hook names before declaring done.

Self-checks that caught problems:
- Measure the spec-named behaviour before editing; one check per criterion; decide sim vs expectation before editing a failure.
- Grep every hook name the ACs use against `sim.debug` (M13, M16).
- Before reimplementing a rule, check whether existing code already has it (M15 reused the classic chooser for 7.5; M16 reused endless state and `endlessTileAt`).
- After endless changes, rerun the classic regression: 4 drones, `clearDrones` no-op, name-addressed `setDrone`, 29-row maze, HUD hidden after reset.

Verification that worked:
- Node script loading `js/sim.js` with a fake `window` (`vm.runInNewContext`).
- Headless Chromium via `file://` with `?test=1`: `errors` empty, `SparkRun.endless` present. Start endless with `reset({ mode: 'endless', seed, phase: 'playing' })`; the title-screen key did not start it.

Tool quirks:
- Write scripts with the Write tool using absolute scratch paths; heredocs with a brace next to a quote were rejected.
- Compound commands (`cd ... && ...`, `; echo`, `| head`, multi-line `node -e` edits) needed approval or were blocked in M15 and M16. Use single plain commands, or Edit the script and run it once.

Process:
- Fix the failing criterion's hook first, then rerun the full set.
- Re-read edited blocks; remove stray debug flags, no-op lines and stubs before finishing (M14, M15).
