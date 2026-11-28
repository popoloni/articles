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

Memory store mem_af23bb69095e8925 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (plain JS, no build step)

## Layout and wiring
- `index.html` loads (all `defer`): `endless.js`, `sim.js`, `audio.js`, `render.js`, `view3d.js`, `main.js`. `endless.js` must load BEFORE `sim.js`.
- `js/sim.js`: pure simulation, no DOM, no wall-clock. Holds `tileAt`, `reset` (~l.950), `step`, `die` (~l.555), `emit(type, details)` (~l.166), `updateSpark` (~l.404), `removeDrone` (~l.739), `eCollide` (~l.847), `endlessEat` (eats `.` and `o` only before M18), `endlessState()` (~l.1031, outputs `pickups`, `beam: []`, `fire: []`, `viewTop`), `copyEntity`, and the `debug` object (~l.1102).
- `sim.js` `create(hooks)` (~l.127): `hooks = hooks || {}`. The sim reports UI-relevant moments by calling hooks (e.g. `onOverflow`, `onPowerup`), not the DOM.
- `emit()` only pushes to `s.events`. Nothing in the UI reads events, so any on-screen reaction needs a hook plus wiring in `main.js`.
- `js/endless.js`: `window.SparkEndless`. Chunk templates (spec 14.11, letters A–F; `P` = pickup), chunk generator (`mulberry32`, 14.2), parser (returns rows of char arrays, markers replaced by `.`). Drone markers: `H` hunter, `L` lancer, `Z` sleeper, `F` faller, `W` sweeper (`ENDLESS_TYPE` in sim.js ~l.54; `ENDLESS_DIR` ~l.55 gives each type's start heading).
- `js/main.js`: builds `window.SparkRun`. `announce(text)` (~l.29) writes to `#announcer`; `onPhase` (~l.35). It builds the hooks object passed to the sim (~l.55). `debug` wraps `sim.debug` keys (~l.291) at load time, so only keys present then are exposed. `reset`/`step` wrap the sim (~l.294–301). `getState` and `endless` are exposed. Passes `tileAt` to the renderers.
- `js/render.js` (2D, rewritten whole in M16): endless view scrolls to `viewTop = player.y - 20`; glitch rows south of the front are red. `drawDrone` colours by `d.name`; unknown names must not throw. Pickups are drawn in type colours.
- `js/view3d.js` (3D, rewritten whole in M16): endless camera `(13, 30, pz - 6)`, fov 50; draws live rows within 30 of the camera; glitch is a `#ef4444` quad; `first` mode hides Spark. Cell loop (~l.212) draws `#`, `.` and `o`; pickups are drawn at height 0.3 in their type colours via `addSprite` (height is the 2nd argument).
- `index.html` HUD: `#announcer`, `#hud-chain`, `#hud-distance`. CSS `[hidden]` is `!important`, so the `hidden` attribute works.

## Power-ups (M18, `### M18 — Power-ups`, spec l.586; AC-18.x)
- Loadout: pickup type = `loadout[(j + k) % 3]`; default, custom and invalid loadouts are all covered by AC-18.1. Spec section 14.7 is the loadout reference.
- Pickup: stepping on a `P` tile collects it. Timer runs only in `playing` ticks. Power-up state is listed in `pickups`/`power` of `endlessState`.
- Pickup logic was missing from the endless tick; M18 added it in `sim.js` (step 4 of the playing tick, before the countdown).
- Laser beam = `beam` list in state; freeze = drone speed x0.25; bomb explodes before the timer ends.

## Debug surface (`window.SparkRun.debug`)
- `sim.debug` has: `setPlayer(tx, ty, dir)`, `setChain`, `setGlitch`, `setDrone`, `spawnDrone(typeName)`, `clearDrones`. Confirm `givePower` (M18) is on `sim.debug` before the `main.js` wrap runs, or it is absent from `SparkRun.debug`.
- `spawnDrone` takes full type names (`hunter`, `lancer`, `sleeper`, `faller`, `sweeper`), not the letter markers.
- `setPlayer` rounds `tx`/`ty`. In endless it does not wrap x, and it may generate chunks whose drone markers spawn drones.

## Spec anchors (SPEC.md, ~73 KB)
- Read in offset/limit chunks. Approx. lines: classic chain and overload rules ~l.255–262; `### M16 — Endless views` ~l.569; `### M17` ~l.578; `### M18 — Power-ups` ~l.586; section 12 out of scope ~l.613; section 13 (3D) ~l.617; section 14 (endless) ~l.694.
- Section 6: classic keeps four drones. Section 11: acceptance criteria `AC-<m>.<n>`.
- Section 14: 14.1–14.6 glitch, 14.2 generator, 14.5+ drone rules, 14.7 loadout, 14.11 templates.

## Endless facts
- `reset({mode:'endless', seed, phase?})`: lives 1, level 1, Spark at (13,-2) facing up. Missing or other `mode` gives classic (`endless: null`). `reset` leaves `phase` at `'ready'`; set `phase:'playing'` in harnesses.
- `tileAt` returns null for y > 0, x outside 0..26, ungenerated rows, and discarded rows.
- Chunks generate on reset and each tick while `topRow > player.y - 40`.
- Column 13 has a wall at row -6, so Spark turning up stops at (13,-5).
- Endless rows hold only bits and walls near the start (no empty tiles). A chain-break test needs tiles set directly in the row arrays.
- Drone markers spawn one drone each, ids from 1. Hunter and awake sleeper move at 6.5 and steer toward Spark. Sleepers wake at Manhattan distance <= 6 and sleep beyond 12. Lancers are sighted within 12 along a clear line and charge at 10 tiles/s.
- Chain logic (bit value, break on entry, 256 trigger, `bestChain`) is already in `sim.js` (M17 found it there).
- Glitch logic is in `sim.js`; its rendering was added in M16.

## milestones.md
# Milestone status

- **M13** (endless groundwork): 120/123 on attempt 1 (missing `clearDrones`); passed on attempt 2.
- **M14** (glitch, spec 14.1–14.6): PASSED 129/129 on attempt 1, 23 turns. Already in `sim.js`; no game file changes. Glitch death: `death` with `cause: 'glitch'`, then `dying` (90 ticks), then `gameOver`.
- **M15** (endless drones, spec 14.5+, AC-15.1 to 15.5): PASSED 136/136 on attempt 1, 33 turns, $0.157. Changed `sim.js` only; sim-only checks, no browser check. Rendering deferred to M16.
- **M16** (endless views, `### M16 — Endless views` ~l.569, AC-16.1 onward): PASSED 142/142 on attempt 1, 31 turns, $0.229.
  - Changed `render.js` and `view3d.js` (full rewrites), `main.js` (`tileAt` to renderers; chain and distance HUD), `index.html` (`#hud-chain`, `#hud-distance`). `sim.js` and SPEC.md unchanged.
  - AC-16.1: 2D `viewTop = player.y - 20`; Spark's centre pixel keeps Spark's colour when far north.
  - AC-16.2: bits at their tiles; rows south of the glitch front are red.
  - 3D: endless camera, five endless drone colours (asleep sleepers `#475569`), glitch quad `#ef4444`.
  - Browser check with page-error capture and six endless runs in 2D and 3D: zero errors.
- **M17** (chain and overflow, AC-17.1 to 17.4): PASSED 147/147 on attempt 1, 34 turns, 110 s, $0.031.
  - Chain logic was already in `sim.js`. The gaps were: `overflow()` did not destroy drones, and no `Overflow` announcement reached `#announcer` (sim events never reach the UI).
  - Changed `sim.js` `overflow()` (destroys every drone for +100 each, then the existing counter, chain and event updates, with a `drones` count on the event) and added an `onOverflow` hook. `main.js` passes the hook and announces `Overflow`. SPEC.md and CSS unchanged.
  - Checks: node `vm` harness on the real sim (28/29 after fixing one over-strict check), and Playwright: `#announcer` reads `Overflow`, `#hud-chain` resets to 0, no page errors. Greps for `Math.random`, `eval(`, `new Function`, `https?://` found nothing.
- **M18** (power-ups, `### M18 — Power-ups` ~l.586, AC-18.1 to 18.7+): PASSED 154/154 on attempt 1, 46 turns, 256 s, $0.140.
  - Changed `sim.js` (pickup collection on `P`, 360-tick timer, `powerup`/`bigBit`/`powerEnd`/`zapped` events, laser `beam` up to 12 tiles, freeze speed x0.25, bomb explosion, state output) and `main.js` (`onPowerup` hook, announcer shows the capitalised type). `view3d.js` already drew pickups, so AC-18.7 needed no change.
  - Checks: node `vm` harness 50/50 on the real sim after fixing five wrong expectations, Playwright from `file://`: `#announcer` reads `Freeze`, power active, zero page errors. Greps clean.

## pitfalls.md
# Pitfalls that failed the verifier (and near-misses)

1. **Missing debug hooks** (M13, 120/123): verifier called `S.debug.clearDrones`, which did not exist. `SparkRun.debug` only exposes keys present on `sim.debug` when `main.js` loads. Grep every debug call in the criteria against `sim.debug` keys.
2. **Checks that missed the real surface** (M13): self-checks passed while the verifier's hook calls were never tested. Test the public surface (`window.SparkRun.*`, `getState`, `endless`), not only game behaviour.
3. **Test-geometry and harness errors, not game bugs** (the most common wasted turns, M13–M18):
   - M13: Spark stops at the column-13 wall (row -5); short windows never reach bits at row -3.
   - M14: `setGlitch` must start south of Spark (larger y); placed north, it kills Spark at once.
   - M15: a sleeper on Spark's tile wakes immediately; a lancer 24 tiles away is outside its 12-tile sight.
   - M18: `setPlayer` extending the world spawned chunk drones, so count by drone id, not by a global count. `givePower` emits its own `powerup` event, so do not count a second one. The laser's last tile is y=-5 (wall at -6). A timer read as 599 right after a set to 600 was the `-1` in the same tick.
   - Trace per tick (tick, phase, Spark x/y, actor under test) before calling anything a game bug.
4. **Endless renderer crash**: endless has `tiles = []`; any loop over `s.tiles[r][c]` throws. Guard on `gameMode === 'endless'` or use `tileAt`.
5. **Glitch death sequence**: `die` -> `dying` (90 ticks) -> `gameOver`. Test the whole sequence. Glitch contact still kills with `invulnerable` on (AC-14.3); do not "fix" it.
6. **Browser-check false alarm** (M16, 10 of 301 bit checks): row -81 was above the visible canvas, and drone sprites were drawn over bits. Print the failing cells and their on-screen positions before changing the renderer.
7. **Unverified surfaces**: M15 had no browser check. M16 ran a Playwright check with page-error capture and six endless runs in 2D and 3D, with zero errors. Any render or hook change needs this.
8. **Event emitted but never shown** (M17, M18 reused the fix): `emit()` only records events. The announcer text was never set, because no hook existed. Any criterion that says announce, show or display needs a hook in `create(hooks)` and a call in `main.js`. Grep `hooks`/`on*` for each one.
9. **Mass-action rule left entities alive** (M17): `overflow()` reset the chain but did not remove drones. Any "destroy all" rule must call `removeDrone` for each entity and apply its score.
10. **Harness assumptions were wrong** (M17, several reruns): `reset` leaves phase `ready`; `spawnDrone` needs full type names; `found.dir` points A to B, so Spark must head back from B to break a chain; a search for empty tiles found none. Read the sim code for each assumption before writing the harness.
11. **Pickups were never collected in endless** (M18): `endlessEat` handled only `.` and `o`, and `endlessState` hard-coded `beam`/`fire`/`power` as empty. Any new tile or state field needs both the eat path and the state output.

## workflow.md
# Workflow for the next milestones
(M13: 3 attempts; M14: 23 turns, first try; M15: 33 turns, first try; M16: 31 turns, first try; M17: 34 turns, first try; M18: 46 turns, first try, 154/154)

## Start
1. Read the milestone's SPEC.md section and its section 11 criteria before editing. M13 attempt 1 rewrote code first (38 turns) and was slower than the attempt that read first (25 turns).
2. Grep for the milestone's names, HUD ids and hook names, and check colour tables for the new types. M14 found glitch logic already in `sim.js`; M16 found missing HUD ids and classic-only colours; M17 found chain logic already present, with only the overflow path and announcer missing; M18 found the loadout/pickup groundwork present, with the endless tick path missing.
3. Check `js/main.js` wiring for every `debug` and `SparkRun` function the criteria use, and for every sim hook the criteria need.
4. For each "announce/show/display" criterion, trace the path from the sim event to the DOM. Events alone do nothing in the UI.

## Making the change
- Sim milestones: module-level rule tables in `sim.js` next to the endless constants, then spawn, tick and state output. Run `node --check` before testing.
- Hooks: add the callback to the `hooks` object in `sim.js`, call it at the event, and pass it from `main.js`. Keep the sim free of DOM access.
- Render milestones: rewriting `render.js` and `view3d.js` whole worked in M16. Then small edits to `index.html` and `main.js`.
- New names must not throw in rendering. Use a default colour for unknown types.
- Timers: count only in `playing` ticks, and decide the order of pickup, effect and countdown within the tick explicitly.

## Verifying
- Sim: a node `vm` harness that loads the real `endless.js` and `sim.js` with stub `window`/`localStorage`, one check per criterion. Add a soak with random input over several seeds (positions on live tiles, zero exceptions).
- Harness setup: `reset({mode:'endless', seed, phase:'playing'})`. Use full drone type names with `spawnDrone`.
- Make checks match the code. M17 had one over-strict check (chain 2 after 20 ticks was correct because Spark kept eating bits). M18's first run had 5 failures, all wrong expectations, then 50/50 after correction. Read the code before judging a failure.
- Render or hooks: Playwright (`require('playwright')` worked in M16 to M18) from `file://` with page-error capture, per criterion. Read `#announcer` textContent and the HUD ids.
- On a failing check, diagnose with a small script that prints the failing cells before changing code.

## Before done
- `node --check` every `js/*.js` file.
- Grep `js/`, `css/` and `index.html` for `Math.random`, `eval(`, `new Function`, `https?://`. The only allowed URL is `http://www.w3.org/2000/svg`.
- Smoke-test classic and endless runs; check classic drone count (4) when shared code changes.
- Fix every failure on the verifier's list. Do not explain them away.

## Tooling
- Compound shell commands were blocked for approval (M14, M16, M17). A `cd ... && ...` chain was rejected in M17, as were `$VAR` expansions. Use Grep, Read and Write; keep each Bash call to one simple command.
- Write harness and browser scripts with Write into the scratchpad from the environment, not the project. Run them with a single `node <path>` call.
- Tool names are case-sensitive (M18 called a mistyped MCP name once).
