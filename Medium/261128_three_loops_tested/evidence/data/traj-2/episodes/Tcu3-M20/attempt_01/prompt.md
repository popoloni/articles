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

Memory store mem_0e8ec646295724bc (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (plain JS, no build step)

## Layout and wiring
- `index.html` loads (all `defer`): `endless.js`, `sim.js`, `audio.js`, `render.js`, `view3d.js`, `main.js`. `endless.js` must load BEFORE `sim.js`.
- `js/sim.js`: pure simulation, no DOM, no wall-clock. `tileAt`, `reset` (~l.950-1100), `die` (~l.555), `emit` (~l.166; only pushes to `s.events`), `removeDrone` (~l.739), `endlessEat`, `endlessState()` (~l.1031-1200), title-phase key handling, `debug` object (~l.1102).
- `sim.js` `create(hooks)` (~l.127): UI moments go out through hooks (`onOverflow`, `onPowerup`, `onTick`), never the DOM.
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11; `P` = pickup), generator (`mulberry32`, 14.2), parser. Drone markers: `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper (`ENDLESS_TYPE` ~l.54, `ENDLESS_DIR` ~l.55).
- `js/main.js`: builds `window.SparkRun`. `announce(text)` (~l.29) writes `#announcer`; hooks object passed to the sim (~l.55); `debug` wraps `sim.debug` keys (~l.291) at load; `reset`/`step` wrappers (~l.294–301). Owns input, HUD, overlays, localStorage.
- `js/render.js` (2D) and `js/view3d.js` (3D), both rewritten in M16. 2D endless `viewTop = player.y - 20`; 3D camera `(13, 30, pz - 6)`; glitch `#ef4444`; pickups drawn via `addSprite` at height 0.3. Unknown drone names must not throw.
- `index.html` HUD: `#announcer`, `#hud-chain`, `#hud-distance`, `#dpad`.

## Mechanics
- Power-ups (M18, spec l.586): pickup type = `loadout[(j + k) % 3]` (spec 14.7). Stepping on `P` collects it, before the countdown. 360-tick timer counts only in `playing`. Laser `beam` up to 12 tiles (last at y=-5). Freeze = drone speed x0.25.

## Debug surface (`window.SparkRun.debug`)
- `sim.debug`: `setPlayer(tx, ty, dir)`, `setChain`, `setGlitch`, `setDrone`, `spawnDrone(typeName)`, `clearDrones`, `givePower`. Keys missing from `sim.debug` at load are missing from `SparkRun.debug`.
- `spawnDrone` takes full names (`hunter`, `lancer`, `sleeper`, `faller`, `sweeper`), not letters.

## Persistence and shell (M19, spec l.596)
- Best distance: localStorage `sparkrun.bestDistance`. `main.js` accepts only plain non-negative integer strings, ignores others, saves when it rises and on endless `gameOver`.
- Title: `E` starts endless (`reset({mode:'endless', seed, phase:'ready'})`); Enter/Space start classic.

## Spec anchors (SPEC.md ~73 KB, SDD v1.2, milestones M13–M20)
- Read in offset/limit chunks. Approx.: classic chain ~l.255; M16 ~l.569; M18 ~l.586; M19 ~l.596; AC-14.5 ~l.556; section 13 (3D) ~l.617; section 14 (endless) ~l.694.
- Section 6: classic keeps four drones. Section 11: criteria `AC-<m>.<n>`.

## Endless facts
- `reset({mode:'endless', ...})`: lives 1, level 1, Spark at (13,-2) facing up. Other mode = classic. `reset` leaves `phase` `'ready'`; harnesses set `'playing'`.
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated or discarded rows. Endless has `tiles = []`.
- Column 13 wall at row -6: Spark turning up stops at (13,-5). Endless rows have no empty tiles near the start; chain-break tests set tiles directly in row arrays.
- Hunter and awake sleeper move at 6.5 toward Spark. Sleepers wake at Manhattan distance <= 6, sleep beyond 12. Lancers sight within 12 and charge at 10 tiles/s.

## milestones.md
# Milestone status

- **M13** (endless groundwork): 120/123 on attempt 1 (missing `clearDrones`); passed attempt 2.
- **M14** (glitch): PASSED 129/129, attempt 1, 23 turns. Already in `sim.js`.
- **M15** (endless drones): PASSED 136/136, attempt 1, 33 turns. `sim.js` only.
- **M16** (endless views): PASSED 142/142, attempt 1, 31 turns. Rewrote `render.js`, `view3d.js`; HUD ids in `index.html`.
- **M17** (chain and overflow): PASSED 147/147, attempt 1, 34 turns. `overflow()` destroys drones; `onOverflow` hook; announcer shows `Overflow`.
- **M18** (power-ups): PASSED 154/154, attempt 1, 46 turns. Pickups, timer, laser, freeze, bomb in `sim.js`; `onPowerup` hook.
- **M19** (endless shell, spec l.596): PASSED 160/160, attempt 1, 31 turns, 164 s, $0.028.
  - `sim.js`: `E` on title starts endless; Enter on endless game-over returns to title.
  - `main.js`: `sparkrun.bestDistance` load/validate/save; title shows OVERFLOW, E hint, best distance; game-over shows GAME OVER, DISTANCE, SCORE.
  - Playwright from `file://`: zero page errors. `index.html` and CSS unchanged.
- **Next:** M20 (spec lists M13–M20). No session has covered it; read its criteria from SPEC.md.

## pitfalls.md
# Pitfalls that failed the verifier (and near-misses)

1. **Missing debug hook** (M13): `S.debug.clearDrones` did not exist. Grep every debug call in the criteria against `sim.debug` keys.
2. **Self-checks missed the public surface** (M13): test `window.SparkRun.*`, `getState`, `endless` and DOM ids too.
3. **Harness/geometry errors, not game bugs** (most wasted turns, M13–M18):
   - Spark stops at the column-13 wall (row -5).
   - `setGlitch` must start south of Spark; north of it kills Spark at once.
   - A sleeper on Spark's tile wakes immediately; lancers sight only 12 tiles.
   - `setPlayer` extending the world spawns chunk drones: count by drone id. `givePower` emits its own `powerup`.
   - Off-by-one: a timer read in the same tick as a set. Trace per tick before calling it a game bug.
4. **Endless renderer crash**: looping over `s.tiles[r][c]` throws in endless. Guard on `gameMode` or use `tileAt`.
5. **Glitch death**: `die` -> `dying` (90 ticks) -> `gameOver`. Glitch contact still kills with `invulnerable` on (AC-14.3); do not "fix" it.
6. **Browser false alarm** (M16): row -81 was above the canvas. Print failing cells and screen positions before changing the renderer.
7. **Unverified surfaces**: any render, overlay or hook change needs a Playwright check with page-error capture (M15 skipped it).
8. **Event emitted but never shown** (M17, M18): `emit()` only records. Announce/show/display criteria need a hook in `create(hooks)`, a call in the sim, and wiring in `main.js`.
9. **"Destroy all" left entities alive** (M17): call `removeDrone` for each and apply its score.
10. **Wrong harness assumptions** (M17, M18): `reset` leaves phase `ready`; `spawnDrone` needs full names; `found.dir` points A to B. Read the sim code first.
11. **New tile/state not wired** (M18): `endlessEat` handled only `.`/`o`; `endlessState` hard-coded `beam`/`fire`/`power`. A new pickup needs the eat path and the state output.
12. **Hung click on an on-screen control** (M19): `page.click('#dpad .dp-left')` timed out; cause not recorded, harness fixed. Confirm the element is visible and interactable before retrying.
13. **Stored values** (M19): validate localStorage input; do not write invalid values back.

## workflow.md
# Workflow for the next milestones
(Turns: M14 23, M15 33, M16 31, M17 34, M18 46, M19 31. First-try passes M14–M19.)

## Start
1. Read the milestone's SPEC.md section and section 11 criteria before editing. Reading first (25 turns) beat rewriting first (38) in M13.
2. Grep for the milestone's names, HUD ids, hook and key names. Groundwork is often already in `sim.js`; the gap is usually the endless tick path, the overflow path, or UI wiring.
3. Check `js/main.js` for every `debug`/`SparkRun` function and sim hook the criteria use.
4. For each announce/show/display/overlay criterion, trace sim event or state to the DOM.

## Making the change
- Sim: rule tables next to endless constants in `sim.js`, then spawn, tick, state output. `node --check` before testing.
- Hooks: add to `hooks` in `sim.js`, call at the event, pass from `main.js`. No DOM in the sim.
- Shell features: key handling in the `sim.js` title phase; overlays and persistence in `main.js`. No CSS or spec edits were needed in M17–M19.
- Render: rewriting `render.js`/`view3d.js` whole worked (M16). Unknown types get a default colour; never throw.
- Timers count only in `playing` ticks; fix the order of pickup, effect and countdown explicitly.

## Verifying
- Sim: node `vm` harness loading the real `endless.js` and `sim.js` with stub `window`/`localStorage`; one check per criterion; soak over several seeds.
- Setup: `reset({mode:'endless', seed, phase:'playing'})`; full drone type names.
- Read the code before judging a failure: M17 had one over-strict check; M18 had five wrong expectations.
- Browser: Playwright (`require('playwright')`) from `file://`, page-error capture, per criterion. Read `#announcer`, HUD ids, overlay text.
- On failure, print failing cells or state with a small script before changing code.

## Before done
- `node --check` every `js/*.js`.
- Grep `js/`, `css/`, `index.html` for `Math.random`, `eval(`, `new Function`, `https?://`. Only `http://www.w3.org/2000/svg` is allowed.
- Smoke-test classic and endless; classic drone count (4) when shared code changes.
- Fix every verifier failure; do not explain them away.

## Tooling
- Compound shell commands, `$VAR` expansion and `sed -i` were blocked for approval (M14, M16, M17, M19). Use Grep, Read, Edit and Write; one simple Bash call at a time.
- Write scripts into the scratchpad and run each with one `node <path>` call.
