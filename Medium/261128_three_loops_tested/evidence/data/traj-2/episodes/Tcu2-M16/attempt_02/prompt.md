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

Memory store mem_d235438cb27323d6 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase: SPARK RUN (plain browser JS, no build step)

Files (relative to working dir):
- `js/sim.js`: simulation; no DOM, no wall-clock time. IIFE exposing `window.SparkSim.create(...)`. `MAZE` near top. Endless engine (templates, `mulberry32`, `endlessTileAt`) ~line 58. `createSim(hooks)` ~line 265 holds state (`gameMode`, `endless`, `tiles`, `flags`, `drones`). Classic `reset()` ~line 288. Endless reset ~line 714-720. Classic drone init ~line 380; classic hunter return ~line 415. `var debug = {...}` ~line 1043.
- `js/main.js`: loop, input, HUD, overlay, 3D controls, test hook (`test=1`). Calls `SparkSim.create` ~line 54. Builds `SparkRun.debug` by wrapping every member of `sim.debug`. `SparkRun.endless.tileAt` ~line 298 calls `sim.endlessTileAt`.
- `js/render.js`: 2D canvas. Reads `maze`, `s.tiles`. Drone colour by `d.name` ~line 169; draws `s.drones` ~line 272. Renderers read only `name`, `x`, `y`.
- `js/view3d.js`: 3D view; its tile loop must tolerate empty tile arrays.
- `index.html`, `css/style.css`, `js/audio.js`: rarely touched by sim milestones.

Wiring rules:
- New test hook: add it to the `debug` object in `sim.js`. `main.js` picks it up automatically; adding it only in `main.js` does not work.
- State setters also go on `sim.debug` (`setPlayer`, `setGlitch`, `setDrone`; `freezeGlitch` lives in `s.flags`).
- Endless has no classic tiles (`s.tiles` empty). Classic-only paths in sim, render or 3D must branch on `gameMode`.
- Endless tick order: Spark moves and collects; drones move and collide (M15); glitch step `glitchStep()` ~line 790-810; `playTicks` increments; then generation.
- Glitch state is on the endless object (`glitchY`, `glitchSpeed`, `playTicks`). `glitchSpeed` is the effective rate including catch-up.
- `die(cause)` puts the cause string on the `death` event.
- Drones: see `drones.md`. Classic and endless drones both follow spec 7.5.

## drones.md
# Drones (endless mode, M15)

Sources: spec section 15 (AC-15.x), 14.5 (start states and dirs), 14.10 (hook fields), 7.5 (decision rule), 15.6 (overload).

Spawning (AC-15.1):
- Each drone marker in a generated chunk spawns one drone, row-major order. Ids start at 1 each game.
- `drones` is ordered by `id`. Start states and `dir`s per 14.5. Sleepers start asleep.

Behaviour (verified by M15's checks):
- Hunter: speed 6.5, targets Spark, 7.5 rule.
- Sleeper: wakes at Manhattan distance <= 6; sleeps again beyond 12.
- Lancer: sighted along a clear row or column within 12 tiles, then charges; stops at walls.
- Faller: per 14.5.
- Core overload frightens active drones (15.6).
- Glitch destroys any drone it reaches. Drones move and collide before the glitch step.

Tests: freeze the glitch for drone-only checks, and derive expected numbers from the tick code first.

## pitfalls.md
# Pitfalls that cost verifier points (M13 to M15)

1. **Reported value must match the named quantity (M14).** `glitchSpeed` reported base speed 6 during catch-up; spec `v` includes x3, so 18 was expected. Store the effective rate in the reported field. Check what a named field reports, not only what the sim does.
2. **Missing debug hook crashes criteria (M13).** `S.debug.clearDrones is not a function`. Before finishing, grep every hook name the spec or verifier uses (`setDrone`, `spawnDrone`, `clearDrones`, ...) and confirm it exists on `sim.debug`.
3. **Classic-only code runs in endless (M13).** `debug.eatBits` threw on the empty tile array. Return early when `gameMode === 'endless'`.
4. **Test expectations were wrong, not the sim (M13 to M15).** Derive numbers from the code first.
   - Spark moves before the glitch step; use Spark's post-move `y`.
   - A glitch more than 0.5 away does not kill on the next tick. Read Spark's position first.
   - S template wall at (13, -6); upward move from start stops at y = -5. Pick open tiles.
   - Template count is 7 (S plus A to F).
   - Overload: countdown runs before the eat, so after one eat `ticksLeft` is 360.
   - Freeze the glitch (`freezeGlitch`) in tests not about it; a 600-tick sweeper test died to it (M15).
   - Spark moved about 0.125 tiles/tick (M15): reaching a target takes ~24 ticks; a 20-tick limit failed, 60 passed.
   - A lancer that stops at a wall and re-sights from the far side charges back. That is correct; test the stop directly.
   - Spark starting on the core tile never triggers overload in a short run; step until it does.
5. **Classic reset after endless (M13).** Only `highScore` (spec 7.11) may differ from a fresh classic state.
6. **Glitch destroys drones (M15).** A drone the glitch reaches is removed.
7. **Leftover stubs (M15).** A faller block kept an unused `var` and a self-assignment. Re-read each edited block; replace stubs with the exact spec rule.

## spec.md
# Spec details (SDD v1.2, endless mode OVERFLOW, sections 14, 15, 7.5, 6)

- `SPEC.md` is about 73 KB. Find headings first (`grep -n "^## \|^### "`), then read only the current milestone's sections with offset/limit. Line numbers shift. M15 used section 15, 14, 14.10 and 7.5.
- Do not edit SPEC.md. Stay in the working directory.
- 7.5 is the drone decision rule (M15). An older note called it "7.5 tiles/s scroll speed"; no attempt verified that, so confirm the heading before relying on either.
- Endless start (`reset({ mode: 'endless' })`): `gameMode 'endless'`, `lives 1`, `level 1`, `bitsRemaining -1`; all 14.10 `endless` fields at start values. `topRow -47`, `viewTop -22`, `bottomRow 0`, `glitchSpeed 2`. Three chunks, first is `S`. Start tile (13, -2), facing up, ready.
- Chunks: 16 rows by 27 columns. Chunk 0 is `S`; later chunks from `mulberry32(seed + 1000)`. Generation runs after `reset`, every tick, and `debug.setPlayer`. Each chunk logs a `chunk` event. Keep `topRow` -47 with three chunks.
- Drone markers in templates become `.` tiles and spawn drones (M15). Walls stop movement. Eating bits adds score. Endless score carries into `highScore` on classic reset (7.11).

Glitch (M14, 14.1 to 14.4):
- Starts `glitchY` 6, speed 2. Frozen in `ready` and `paused`. Moves 2 tiles in the first 60 `playing` ticks.
- `v = min(6, 2 + 0.25 * floor(playTicks / 600))`; movement per tick `v / 60`.
- Catch-up: while `glitchY - player.y > 20`, the rate is x3; reported `glitchSpeed` is that effective `v` (18 at cap).
- Contact: `glitchY - player.y < 0.5` kills Spark, cause `'glitch'`, ignores `invulnerable`; `lives` becomes 0; dying-to-gameOver path (90 ticks).

Hook contract (M15, 14.10):
- `getState().endless` drone list ordered by `id`, each with `id`.
- `spawnDrone(type, x, y, dir?)` returns the id. `setDrone(id, ...)` in endless; by name in classic. `clearDrones` as in pitfalls 2.
- Check field names against 14.10 before writing the getter.

No attempt verified the scroll speed. Add an explicit check if a milestone covers it.

## workflow.md
# Workflow and self-checks

Results:
- M13: att 1, 32 turns, $0.191, 120/123. Att 2, 19 turns, $0.093, 123/123 (grepped the named debug helper first).
- M14: att 1, 30 turns, $0.029, 128/129 (reported speed). Att 2, 10 turns, $0.014, 129/129 (read spec and glitch code, measured movement, changed one thing).
- M15: att 1, 39 turns, 341 s, $0.237, 136/136. Read section, 14.10, 7.5 and tick code first; one Node script of 37 checks; classic regression; headless browser check. Two failing checks were test errors.

Self-checks that caught problems:
- Measure the spec-named behaviour before editing.
- One Node check per criterion; for each failure, decide sim vs expectation before editing.
- Log spec-named values and compare with the formula.
- Before reimplementing a rule, check whether existing code already has it (M15 reused the classic chooser for 7.5).
- After endless changes, rerun the classic regression (4 drones, `clearDrones` no-op, name-addressed `setDrone`).

Verification that worked:
- Node script loading `js/sim.js` with a fake `window` (`vm.runInNewContext`).
- Headless Chromium (Playwright) via `file://` with `?test=1`: `errors` empty, `SparkRun.endless` present, 2D and 3D step. Start endless with `reset({ mode: 'endless', seed, phase: 'playing' })`; the title-screen key did not start it.
- Determinism (same seed equal; different seed differs), classic-after-endless diff, and a long endless run without exceptions (M14: 3000 ticks).

Tool quirks:
- Heredocs with a brace next to a quote were rejected; write scripts with the Write tool, using absolute scratch paths (a relative path resolved wrongly in M15).
- Compound `cd ... && ...` commands needed approval or were blocked. Use single plain commands with absolute paths, or Edit the script and run it once.
- A stray line broke `page.evaluate` with a SyntaxError; re-read the script before rerunning.

Process:
- Fix the failing criterion's hook first, then rerun the full set.
- Read tick code before numeric expectations (pitfalls 4).
- Remove stray debug flags and no-op lines before finishing (M14 `glitchContact`; M15 no-op faller line).
