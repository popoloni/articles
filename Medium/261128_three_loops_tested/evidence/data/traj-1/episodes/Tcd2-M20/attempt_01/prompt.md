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

Memory store mem_5ca49dec4437ab5d (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (workspace root)

- `SPEC.md`: read-only. Criteria in §11. Endless mode is §14 (milestones M13–M20, headed `### M15 — ...`; grep the heading).
- `index.html`: scripts load with `defer`. `js/endless.js` loads before `js/sim.js`.
- `js/sim.js`: IIFE, no DOM, no wall clock. `PHASES` (~61), `updateSpark` (~418, `nextDir` steering shared by both modes), `updateDrone` (~460, classic movement reused by endless), `s.drones` set in reset (~260), `input` (~846), `getState` (~911).
- Title keys (`input`): Enter/Space start classic; `KeyE` starts endless (M19: seed 1, default loadout, phase `ready`).
- Phase loop (~1085): `playing` calls `endlessPlayingTick` when `s.gameMode === 'endless'`, else `playingTick`.
- `endlessPlayingTick` (~670) follows §14.4 order: Spark move and collect, glitch move and contact (~690), drones, overload timer.
- Endless helpers: `endlessTile` (~189), `breakChain` (~79), `addChunk`, `updateDistance`, `endlessEat`. `newEndless` holds the drone id counter (starts at 1 per game). `addChunk` spawns on markers `H`, `L`, `Z`, `F`, `W` in row-major order.
- `sim.debug`: `setDrone(id, …)`, `clearDrones`, `spawnDrone(type, x, y, dir?)` (returns id), `setGlitch`, `freezeGlitch`, `setChain`. Each must be a no-op in classic mode, emit no events and change no score.
- `js/endless.js`: 7 chunk templates S, A–F (27×16, §14.11), seeded generator, loadout rules. Pure data.
- `js/main.js`: loop, input, HUD, overlay, announcer (`#announcer`). `TEST_MODE` on with `test=1`. `window.SparkRun` (~280) exposes `reset`, `step`, `getState`, `debug` (wraps every `sim.debug` key), `endless.tileAt`. M19 wiring: title and game-over text, announcer, best-distance load/save (save from `updateHud`).
- `js/render.js` (~255+) and `js/view3d.js` (~150+) iterate `s.drones`. Endless drone names are missing from classic colour tables, so guard them.

State:
- `reset({ mode: 'endless' })` starts endless; plain `reset()` starts classic.
- `getState().endless` is null in classic. `bestDistance` lives there, not at top level.
- `getState().drones` is sorted by `id`.
- Initialise every new state field, or it stays `undefined` (M13 `distance` did).

## pitfalls.md
# Pitfalls that failed the verifier, and self-checks that caught them

- **Missing hooks crash criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" (120/123). Check every hook the milestone names exists.
- **Reported vs applied value (M14, AC-14.2).** The ×3 catch-up moved the glitch, but `glitchSpeed` reported base speed: "expected 18, got 6". Attempt 2 closed it as "cannot reproduce". Attempt 3 reported the effective speed and passed. The verifier's expected value decides.
- **Derive harness numbers from the spec formula.** M14 attempt 1 used a wrong tick count. Speed reaches its cap of 6 only at playTicks ≥ 9600.
- **Harness phase.** The glitch does not move during `ready` (120 ticks). Step to `playing` first.
- **Catch-up drift.** Moving north leaves catch-up, so long windows shrink deltas. Measure per tick or hold Spark still.
- **Chunk rows.** Chunk index = floor(−y / 16) for y ≤ 0. `-(y+15)` was off by one.
- **Walls block positions.** Spark stopping at (13, −5) is correct (§5.6). Don't change the engine to reach it. Measure motion from run start, before the wall (M19).
- **Templates must be exact.** Copy §14.11 by script; 27 characters per row, walls at both edges.
- **Static grep scans comments.** A comment with `Math.random` failed AC-12.5. Describe rules in words. Keep `Math.random`, `Date.now`, `performance.now`, `setTimeout`, `setInterval` out of `js/` and `index.html`. M19's brace-glob grep returned "No files found"; confirm it scans a known file before trusting a clean result.
- **Hidden controls.** The D-pad is hidden at desktop width, so Playwright `click` timed out (M19). Fire the handler directly or resize.
- **Harness bugs looked like game bugs (M19).** `bestDistance` was read at top level (it sits under `endless`). Fix the harness first.
- **Draw code.** `step()` in view3d has no try/catch. Guard endless drone names in `render.js` and `view3d.js` (M15).
- **Glitch-pass tests.** The glitch passes only drones south of Spark. M15's drone at row −20 failed; row −1 with the glitch at −0.6 worked.
- **Glitch ends soaks.** With the glitch live, endless soaks end within a few hundred ticks. Use `freezeGlitch`.

Self-checks that caught problems:
- Endless soak: several seeds, thousands of ticks; no exceptions, no duplicate drone ids, every drone on a live walkable tile.
- Classic regression: title, ready, play, pause, game over, soak (M15, M19 passed).
- Playwright smoke test (`file://` with `?test=1`): collect `pageerror`, assert via `getState()`.
- `node --check` on each edited script (M19).

## spec_details.md
# Spec details that were easy to misread (§14, endless mode)

- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`; later chunks come from `mulberry32(seed + 1000)`. Add while `topRow > player.y − 40`. Chunk j covers rows −16j−15 to −16j.
- **Views (§14.8):** 2D shows 29 rows from `viewTop = player.y − 20`.
- **Overload:** 360 ticks. **Chain:** breaks when Spark steps onto an emptied tile; emit `chainBroken` with the length.
- **Turns** happen at tile centres. Walls stop Spark (§5.6). Reversing is allowed.
- **`tileAt`:** `null` for rows with y > 0 and for rows below `glitchY + 2`.
- **Randomness:** all seeded. `Math.random` is banned (AC-12.5).
- **Best distance (M19):** `sparkrun.bestDistance` in `localStorage`; load at start-up, accept only plain non-negative integers, save on change. Classic high score is `sparkrun.highScore`.

Glitch (§14.4, M14):
- `glitchY` starts at 6, moves only in `playing`, north: `glitchY −= v / 60`.
- `v = min(6, 2 + 0.25 × floor(playTicks / 600))`, ×3 while `glitchY − player.y > 20`.
- `glitchSpeed` in `getState` is the effective `v` including ×3. Re-read §14.4 and §14.10 first.
- No setter for `playTicks`; step ~9600 playing ticks with the glitch frozen to test the cap.
- Contact: `glitchY − player.y < 0.5` kills Spark (`death` `{ cause: 'glitch' }`), ignoring `invulnerable`; game over ~90 ticks later. Passed drones emit `droneLost`.

Drones (§7.3–7.7, M15):
- Spawn from chunk markers with increasing ids.
- Docked drones stay put. Leaving drones move at 4 tiles/s to column 13, up through the gate to (13, 10), then become `active` with `dir = left`.
- Hunter: speed 6.5, target = Spark's tile. Sleeper wakes at Manhattan distance ≤ 6, then chases.
- `spawnDrone`, `clearDrones`, `setDrone(id, …)` must work in endless games (AC-15.1).

## workflow.md
# Workflow that worked

- **Read the workspace first.** M13 attempt 2 found the engine present, added one hook, passed 123/123 in 18 turns ($0.094). Attempt 1 took 43 turns and passed 120/123. M19 found the endless state already present and needed only shell code.
- **Shell-only milestones are cheap.** M19 changed one `KeyE` branch in `sim.js` and overlay/announcer/storage in `main.js`. It passed 160/160 on attempt 1 (33 turns, $0.038).
- **Use the verifier's failure lines as the checklist.** Fix those, then re-run. Never close a failing criterion with "cannot reproduce, no change" (M14 attempt 2 failed again).
- **Keep shell commands simple.** Compound commands, chained `sed -i`, heredocs and braces next to quotes were rejected or needed approval (M14, M15). Use the Write tool for scripts, run `node <file>` alone, edit with Edit.
- **Playwright:** `require('playwright')` by global name works. Use `file://` with `?test=1`. Keep harness scripts in the scratchpad.
- **Node harness:** load `js/endless.js` then `js/sim.js` in a `vm` context with `window = {}`.
- **Per-tick repro** exposes catch-up exits that totals hide (M14).
- **Derive data by script** from SPEC.md and compare character by character.
- **Endless soak:** several seeds, thousands of ticks, glitch frozen (M15: six seeds × 3,000 ticks).
- **Results:** M13 120/123 then 123/123. M14 128/129, 128/129, then 129/129. M15 136/136 on attempt 1 (39 turns, $0.159). M19 160/160 on attempt 1. Sessions cover M13–M15 and M19 only; M16–M18 and M20 are untested.
