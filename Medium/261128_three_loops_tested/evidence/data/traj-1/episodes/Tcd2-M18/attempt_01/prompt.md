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

Memory store mem_65130306b0cf31d8 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (workspace root)

- `SPEC.md`: read-only, ~73 KB, read in ranges. Acceptance criteria in §11. Endless mode is §14 (milestones M13–M20, headed `### M15 — ...`; grep the heading).
- `index.html`: scripts load with `defer`. `js/endless.js` must load before `js/sim.js`.
- `js/sim.js` (~1050+ lines): IIFE, no DOM, no wall clock. `MAZE` (~102), `mulberry32`, `createSim` (~123), `tickOnce` (~750), `reset` (~796), `step` (~839), `input` (~846), `getState` (~911), `window.SparkSim`.
- Classic drones: `NAMES`, `START`, `DOCK_CENTRE`, `droneSpeed`, `updateDrone` (~460); `s.drones` set in reset (~260). Endless drones reuse this movement code.
- Endless in sim.js: `resetEndlessPositions`, `endlessTile` (~189), `updateSpark`, `endlessEat`, `updateDistance`, `addChunk`, `breakChain` (~79), `tileYOf`/`tileXOf`.
- `endlessPlayingTick` (~670) runs §14.4 order: Spark move and collect, glitch move and contact (~690), drones, overload timer.
- M15 endless drones: `newEndless` holds the drone id counter (starts at 1 per game). `addChunk` spawns a drone on each marker `H`, `L`, `Z`, `F`, `W` in row-major order. Types: sweeper, hunter, faller, lancer, sleeper.
- `sim.debug` (end of sim.js): `setDrone(id, …)`, `clearDrones`, `spawnDrone(type, tileX, tileY, dir?)` (returns id), `setGlitch`, `freezeGlitch`, `setChain`. Every hook must be a no-op in classic mode, emit no events and change no score.
- `js/endless.js`: 7 chunk templates S, A–F (27×16, §14.11), seeded generator, loadout rules. Pure data and functions.
- `js/main.js`: loop, input, HUD, overlay, 3D controls. `TEST_MODE` on with `test=1`. `window.SparkRun` (~280): `reset`, `step`, `getState`, `debug` (built by wrapping every `sim.debug` key, so new hooks are exposed automatically), `endless.tileAt`.
- `js/render.js` (drone draw ~255+) and `js/view3d.js` (~150+) iterate `s.drones`. Endless drone names are missing from the classic colour tables, so their draw code needs guards (M15 added them).
- `js/audio.js`: audio.

Reset and state:
- `reset({ mode: 'endless' })` starts endless; plain `reset()` starts classic.
- `getState()` returns `gameMode` and an `endless` object (null in classic). Its 17 M13 fields: beam, bestChain, bestDistance, bottomRow, chain, chunks, distance, fire, glitchSpeed, glitchY, loadout, overflows, pickups, playTicks, power, topRow, viewTop. M14 added `freezeGlitch` (set in `reset` and `setFlags`).
- `getState().drones` (M15) is sorted by `id`, with id, name, x, y, dir, state, target, speed.
- Initialise every field you add to a state object, or it stays `undefined` (M13 `distance` did).

## pitfalls.md
# Pitfalls that failed the verifier, and self-checks that caught them

- **Missing debug hooks crash criteria.** M13: no `clearDrones` gave "S.debug.clearDrones is not a function" (AC-13.4/13.5/13.6 failed, 120/123). Check every hook the milestone names exists, by name, before finishing.
- **Reported vs applied value (M14, AC-14.2).** Attempts 1–2 failed "expected 18, got 6": the ×3 catch-up was applied to movement but `glitchSpeed` reported the base speed. Attempt 2 changed nothing after "cannot reproduce" and still failed. Attempt 3 passed after `glitchSpeed` reported the effective speed and the glitch moved by that value / 60. The verifier's expected value decides, not your self-check.
- **Check your own harness arithmetic.** Derive expected values from the spec formula first (M14 attempt 1 used a wrong tick count). Speed hits the cap of 6 only at playTicks ≥ 9600.
- **Harness phase.** The glitch does not move during `ready` (120 ticks). Step to `phase === 'playing'` before measuring.
- **Catch-up measurements drift.** Spark moving north leaves catch-up, so long windows give smaller deltas. Hold Spark still, or measure per tick.
- **Chunk row mapping.** Chunk index = floor(−y / 16) for rows y ≤ 0. The harness formula `-(y+15)` was off by one chunk.
- **Walls block expected positions.** Spark stopping at (13, −5) was correct (§5.6). Do not change the engine to reach a wall-blocked position.
- **Templates must be exact.** Copy §14.11 from SPEC.md by script. Each row: 27 characters, walls at both edges.
- **Static grep scans comments too.** A comment containing `Math.random` failed AC-12.5. Describe rules in words. Keep `Math.random`, `Date.now`, `performance.now`, `setTimeout`, `setInterval` out of `js/` and `index.html`. Scope the grep to those paths; SPEC.md quotes the tokens.
- **Classic regressions.** M13 and M14 ran only spot checks of M1–M12. Run a broader classic check before finishing.
- **Draw code and 3D.** `step()` in view3d has no try/catch, and its renderers read only classic fields. Endless drone names are missing from the classic colour tables, so `render.js` and `view3d.js` need guards (M15 added them).
- **Glitch-pass tests need the drone south of Spark.** The glitch only passes drones south of Spark. M15's first harness put the drone north of Spark (row −20) and failed. Row −1 with the glitch at −0.6 worked.
- **Glitch ends soak runs early.** With the glitch live, endless soaks ended within a few hundred ticks (the glitch ignores invulnerability). Use `freezeGlitch` for long drone soaks.

Self-checks that caught real problems:
- Soak: several seeds, thousands of ticks, assert no exceptions, no duplicate drone ids, every drone on a live walkable tile.
- Playwright smoke test (`file://` with `?test=1`): collect `pageerror`, assert via `getState()`.

## spec_details.md
# Spec details that were easy to misread (§14, endless mode)

- **Start state:** endless `reset` gives level 1, lives 1, `bitsRemaining` −1, Spark at (13, −2) facing up.
- **Chunks:** chunk 0 is `S`; later chunks come from `mulberry32(seed + 1000)`. Add chunks while `topRow > player.y − 40`. Chunk j covers rows −16j−15 to −16j.
- **Overload:** lasts 360 ticks in endless.
- **Chain:** breaks when Spark steps onto an emptied tile. Emit `chainBroken` with the chain length.
- **Turns** happen at tile centres. Walls stop Spark (§5.6). Reversing is allowed.
- **`tileAt`:** `null` for rows with y > 0, and for rows below `glitchY + 2` (discarded by the glitch).
- **Randomness:** all seeded. `Math.random` is banned (AC-12.5).

Glitch (§14.4, M14):
- `glitchY` starts at 6, moves only in `playing`, north: `glitchY −= v / 60`.
- `v = min(6, 2 + 0.25 × floor(playTicks / 600))`, ×3 while `glitchY − player.y > 20` (catch-up).
- `glitchSpeed` in `getState` is the effective `v` including ×3 (the form that passed in M14 attempt 3). Re-read §14.4 and §14.10 before editing.
- No setter for `playTicks`. To test the cap, step ~9600 playing ticks with the glitch frozen during warm-up.
- Contact: when `glitchY − player.y < 0.5`, Spark dies (lives 0, `death` `{ cause: 'glitch' }`), ignoring `invulnerable`; gameOver ~90 ticks later.
- Drones the glitch passes emit `droneLost`.

Drones (§14.4, §7.3–7.7, M15):
- Spawn from chunk markers with increasing ids; `drones` ordered by `id`.
- Classic rules reused. Docked drones stay put. Leaving drones move at 4 tiles/s to column 13, up through the gate to (13, 10), then become `active` with `dir = left` (§7.3).
- Hunter: speed 6.5, target = Spark's tile (rule 7.5). Sleeper wakes at Manhattan distance ≤ 6, then chases.
- `spawnDrone`, `clearDrones`, `setDrone(id, …)` must work in endless games (AC-15.1).

## workflow.md
# Workflow that worked

- **Read the current workspace first.** M13 attempt 2 found the engine already present, added the one missing hook, and passed 123/123 in 18 turns ($0.094). Attempt 1 took 43 turns ($0.485) and passed 120/123.
- **Use the verifier's failure lines as the checklist.** Each gives the criterion ID, category and error. Fix those first, then re-run.
- **Never close a failing criterion with "cannot reproduce, no change".** M14 attempt 2 did this and failed again. Re-read the spec formula and the verifier's numbers, match the spec's literal wording, re-check.
- **Keep shell commands simple.** Compound commands (`&&`, `|`, `;`), `sed -i` chained with `node`, heredocs, and braces next to quotes were rejected or needed approval (M14, M15). Write scripts with the Write tool, run `node <file>` alone, and make small script edits with Edit.
- **Playwright:** `require('playwright')` by global name worked (a local `node_modules` path does not exist). Use `file://` with `?test=1`.
- **Node harness:** load `js/endless.js` then `js/sim.js` into a `vm` context with `window = {}`, then call the exposed hooks.
- **Phases:** title, then ready (120 ticks), then playing.
- **Per-tick repro:** measure per-tick deltas, not only totals (this exposed the M14 catch-up exit).
- **Derive data by script** from SPEC.md, then compare character by character.
- **Broader classic check at the end.** M15 ran a classic soak and smoke check, which passed. Keep doing this.
- **Endless soak:** several seeds, thousands of ticks, glitch frozen (M15: six seeds, 3,000 ticks each).
- **Results so far:** M13 — 120/123, then 123/123. M14 — 128/129, 128/129, then 129/129. M15 — 136/136 on attempt 1 (39 turns, 270 s, $0.159). Sessions cover M13–M15. Later milestones are untested.
