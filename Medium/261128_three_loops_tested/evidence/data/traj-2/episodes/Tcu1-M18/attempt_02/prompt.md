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

An independent verifier ran the hidden acceptance tests on the current workspace. Failing criteria:
- AC-3.2 [ai] (REGRESSION: passed before): scout target with Spark on (13,19) facing left: expected [9,19], got [13,19]
- AC-3.3 [ai] (REGRESSION: passed before): pincer target (Spark (6,19), hunter (10,4)): expected [2,34], got [6,19]
- AC-3.4 [ai] (REGRESSION: passed before): drifter target (near: drifter (5,19), Spark (9,19)): expected [0,30], got [9,19]
- AC-3.6 [ai] (REGRESSION: passed before): scout leaving (5,4) heading left (target (4,3): up/left tie -> up); position (5.00,4.35): expected "up", got "down"

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_1362e5626fcc30a8 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build)

Paths are relative to the project root. Line numbers drift between milestones: grep for names.

- `index.html`, `css/style.css`. `js/audio.js` is unrelated to sim logic.
- `js/sim.js`: pure simulation, no DOM, no wall clock. IIFE, `'use strict'`. Holds MAZE, TEMPLATES,
  `mulberry32`, `speedTable`, `modeSchedule`, `PHASES` (~line 56), `emit(type, details)`, `die(cause)`,
  `checkCollisions`, `refreshDerived`, `reset(opts)` (~1040), `tickOnce` (~1115, `switch (s.phase)`),
  `getState`, `newGame`, `key(code)`, and the `debug` object (~1283, near the end).
  Endless block starts at `// ---- endless world (section 14) ----` (~line 700).
- `js/main.js`: page shell, real-time loop, input, HUD, overlay, 3D controls, `window.SparkRun` hook
  (active with `?test=1`).
  - `SparkSim.create({onSfx, onPhase, onMute, onTick, ...})` (~line 56) is where sim hooks are wired.
  - `announce(text)` (~line 30) writes `#announcer` (aria-live). It is called only from `onPhase`
    today; other events need a hook to be announced.
  - Every `sim.debug.*` key is forwarded automatically; a new debug helper needs no main.js edit.
  - The hook exposes `reset`, `step` (sim step plus 3D redraw), `endless.tileAt`, and debug helpers.
  - `view3d` is NOT on the hook (no `view3d.glide` or `view3d.snap`). Drive time with `SparkRun.step()`.
- `js/render.js` (2D) and `js/view3d.js` (3D) read `s.tiles` and `s.drones` as objects.
  - Endless: they read `s.endless.rows`. 2D `viewTop = player.y - 20`, so Spark sits 20.5 tiles below the
    top edge. Rows beyond the glitch front are drawn red-only.
  - 3D endless `top` camera target is `(13, 30, pz - 6)`, fov 50. First-person hides Spark.

Sim hooks and events:
- `hooks` is in scope inside sim.js. To surface a sim event to the page, add an optional `hooks.onX(s)`
  call next to the `emit(...)` and pass it from main.js. This works in both the real loop and the test hook.
- `emit` pushes to `s.events` (capped at 50). Events carry `tick` and `type`.

HUD:
- `index.html`: `#hud-chain` and `#hud-distance` are the VALUE elements (textContent = the number).
  Their labels `CHAIN` / `DISTANCE` are separate sibling spans. Both sit in `hud-endless` groups that
  are hidden in classic mode.
- `main.js` `updateHud()` writes them through `setText` (cached, writes only on change).

Game phases:
- Order: title, ready, playing, paused, dying, levelComplete, gameOver.
- `ready` lasts 120 ticks (`phaseTicks >= 120`) before `playing`. Tests that need `playing` should call
  `reset` with `phase:'playing'`, or wait 120 ticks.

Endless mode (M13):
- `reset({mode:'endless', seed, phase, loadout, score})` sets `gameMode:'endless'`, `lives:1`,
  `level:1`, `bitsRemaining:-1`, and the `endless` object from SPEC 14.10. Classic `reset()` gives
  `gameMode:'classic'` and `endless:null`.
- Spark starts at (13,-2) facing up, 7.5 tiles/s when playing.
- Chunk 0 is template `S`; later chunks use the spec's `mulberry32(seed + 1000)` sequence. Seed 1
  gives `ABABDFDFECAA`. Templates are 16 rows x 27 cols.
- Chunk 0 has a wall at row -6, col 13, so Spark stops there. Check the template before calling a stop a bug.
- Key `E` on the title screen starts an endless game (`key()` in sim.js, added in M16 attempt 2 per
  SPEC 14.9). Its effect on the verifier was not isolated.

Chains, bits and overflow (M17, endless block, SPEC 14.6–14.7):
- `chain` counts bits eaten in a row. Each eaten bit (big and magnet bits included) increments `chain`
  BEFORE its value is computed: value = `10 * (1 + floor((chain - 1) / 64))`. Bit 1 is worth 10,
  bit 65 is worth 20.
- The bit event carries `value` and `chain`. A `chainBroken` event reports the broken length.
- `endlessOverflow()` fires at the chain cap (255 in the spec): chain resets to 0, `overflows` +1,
  `bestChain` is kept, drones are cleared, and each cleared drone adds score. It emits `overflow`.
- Debug helpers for chain tests: `setChain`, `eatBits`, `setScore`, `setFlags`, `spawnDrone`, `setPlayer`.
- Spark's path can be all bits (column 13 in the M17 template). Eating every step then raises the chain
  each tick. Pick a start tile with an empty neighbour to test a break.

Glitch hazard (M14, endless block):
- `glitchY` starts at 6 and moves only on `playing` ticks. Speed is `min(6, 2 + 0.25 * floor(playTicks / 600))`
  tiles/s, tripled while `glitchY - player.y > 20`. `getState` reports `glitchY` and `glitchSpeed`.
- When `glitchY - player.y < 0.5`, `die('glitch')` runs (`cause:'glitch'`). It ignores `invulnerable`.
- Test helpers: `freezeGlitch` flag (in `setFlags`) and `debug.setGlitch`.

Endless drones (M15, endless block of `js/sim.js`):
- Spawn: `ensureChunks` (~730-740) spawns one drone per marker in row-major order. Map: `H` hunter,
  `L` lancer, `Z` sleeper, `F` faller, `W` sweeper (`ENDLESS_TYPE`, ~802). Ids start at 1 per game.
  `s.drones` stays ordered by id. Endless mode fills `s.drones` (an old note saying it stays empty is stale).
- API: `spawnDrone(type,x,y,dir?)` returns the id (null outside endless). `setDrone(id,...)`.
  `clearDrones` is a no-op outside endless.
- Behaviour: `eSight`, `eSpeedFor` (asleep = 0, frightened = 4), `updateEndlessDrone`.
  Hunter 6.5 tiles/s, chases Spark's tile. Sleeper wakes at Manhattan <= 6, sleeps beyond 12.
  Lancer sights a clear row or column within 12, charges at 10 tiles/s, stops at walls.
- Collisions: `endlessCollisions`. An active drone kills via `die('drone')` unless `invulnerable`.
  Asleep drones are harmless.
- Tick: `endlessPlayingTick` runs Spark movement, distance, collection, drone updates, then collisions.
  `refreshDerived` already calls `refreshEndlessDerived` in endless mode; do not call it again.
- Classic tick loops over the 4 drones with `updateDrone`, guarded by `freezeDrones`. Endless has its own path.

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

1. **Missing test-hook functions crash the verifier.** Every `debug.*` name the criteria call must exist.
   Grep the criteria for `debug.` and check each name before finishing. `clearDrones` must no-op outside endless.

2. **Copy spec algorithms verbatim.** A re-written `mulberry32` behaved the same but was rejected.
   Use the SPEC 14.2 code exactly. Same for the chain bit-value formula (SPEC 14.6).

3. **Generate chunks in every phase.** SPEC 14.2 requires generation after every endless tick, not only in
   `playing`. Fix: call `ensureChunks()` at the end of `tickOnce`.

4. **Tests need enough ticks.** About 20 ticks never reaches the generation threshold
   (`topRow > player.y - 40`). Drive Spark north until generation triggers.

5. **Wall stops are not bugs.** Chunk 0's wall stops Spark, and lancers stop at walls. Check the template first.

6. **Shared-code regressions.** Changes to the tick loop or generator affect classic mode. After any shared
   change, run classic checks: AC-1.5/1.7 start, AC-2.1 speed (7.5 tiles in 60 ticks), AC-3.8 scatter for
   360 ticks then chase.

7. **Mode-specific fields must exist in both modes.** `getState` needs `gameMode` and `endless`. Classic-only
   debug helpers need guards so they do not break endless games.

8. **Idle Spark dies to the glitch in long tests.** Keep Spark about 10 tiles ahead of `glitchY`, or set
   `freezeGlitch` when the test is not about the glitch.

9. **`invulnerable` does not stop the glitch.** `die('glitch')` ignores it. Do not use it to survive long tests.

10. **Every gating flag must cover both tick paths.** `freezeDrones` must also gate endless drones (M15 failed
    AC-15.3 at 135/136: a sleeper on Spark's tile woke and killed Spark). Fix (136/136): skip the endless drone
    update loop when `s.flags.freezeDrones`, but keep target computation and collisions running, as SPEC 6 says.

11. **Do not duplicate `refreshEndlessDerived`.** `refreshDerived` already calls it in endless mode.

12. **Check your own test expectations.** Several checks were wrong in M15 and M17: a score that included a
    bit eaten that tick, `drones.length === 0` after later chunks spawn drones, and a chain-break expectation
    while Spark was eating bits along an all-bit column. Confirm a failing check against the spec and the
    template before changing the sim, and check the test too.

13. **A `[dom]` criterion reads `textContent` of the id the spec names (M16, 141/142 twice).** AC-16.6 expected
    `#hud-chain` / `#hud-distance` to show numbers, but the ids sat on the static "chain"/"distance" labels.
    Fix (142/142): put the value in the named element and move the label into a sibling span. Before blaming
    the criterion, compare the spec sentence with the real element ids.

14. **Do not rewrite the renderers when the verifier fails one check (M16 attempt 1).** It rewrote `render.js` and
    `view3d.js` wholesale, took 30 turns ($0.117), and still failed only the HUD check. Fix the failing element.

15. **Canvas pixel tests read stale frames (M16).** The 2D canvas is drawn in the rAF loop. After synchronous
    `SparkRun.step()` calls, wait for a frame before sampling pixels.

16. **Pixel-test geometry (M16).** In first-person, Spark's centre can be behind the camera (`project` returns
    null, so the check proves nothing). A vertical glitch quad is edge-on from straight above. Drones may sit
    above the top camera's view. Place the scene inside the frame before judging a colour.

17. **Announcements need a hook (M17).** Sim events do not reach the page on their own. `announce` in main.js
    runs only from `onPhase`, so an `overflow` event was silent until an `onOverflow` hook was added. Any
    criterion that says "announces" or "shows" an event needs a page-side path, not just a sim event.

18. **A thrown error in a check script hides all output (M17).** A check that read `.value` of an undefined
    event crashed the script before anything printed. Guard event lookups and print each check as it runs.

## workflow.md
# Workflow that worked

Verifier history: M14 129/129, M15 136/136, M16 142/142 (after one HUD markup fix),
M17 147/147 on the first attempt (42 turns, $0.037; the sim already had most of the chain logic).

- Read SPEC.md one section at a time (~73 KB). Relevant ranges: section 14 (endless, ~line 700+),
  14.6 chains (~line 756), section 6 (test hook contract, `freezeDrones`), and the criteria for the current
  milestone. Do not edit SPEC.md. Before editing, grep the spec for the exact words of a failing criterion
  (for example "asleep", "hud-chain", "announces") and read the rule text.
- Before writing new code, grep for the feature's words in `js/`. In M17 the chain and overflow logic was
  already present and only the announcement was missing, so a small hook was enough.
- Start from the verifier's failing line, and find the element or function it names. Reproduce it in a
  scratch script (outside the project directory) before touching the code.
- Cheapest passes so far: M16 attempt 3 (15 turns, $0.010) and M17 (42 turns, $0.037, all checks green).
  Both were minimal edits. M16 attempt 1 (30 turns, $0.117) rewrote whole files and was worse.
- Grep `endless|glitch|ensureChunks|tickOnce|debug|freezeDrones` in `js/sim.js` to find ranges. Grep
  `drones|tiles|hud` in `render.js`, `view3d.js`, `main.js` and `index.html` before changing state shape or ids.
  For a new sim-to-page event, grep `hooks\.` and `onTick|onPhase` to find the wiring.
- Verification pattern:
  1. Node script in the scratch directory loads `sim.js` and checks each criterion, plus classic regressions.
     Run `node <file>` and filter for non-PASS lines. If a check fails, confirm the sim against the spec first.
     Start test games in `playing` (reset with `phase:'playing'`) instead of waiting out the 120-tick `ready`.
  2. `node --check js/sim.js` (and `main.js` / `render.js` / `view3d.js` if edited).
  3. Extract TEMPLATES (from `var TEMPLATES = {` to the closing `};`). Check each is 27 wide with walls at both
     edges, and that `ensureChunks` matches the spec sequence.
  4. Grep `js/`, `index.html`, `css/` for `Math.random`, `eval(`, `new Function`, `https?://`. Expect none
     (the SVG namespace string is the only allowed `http://`).
  5. Browser smoke test on `file://` with `?test=1` (Playwright: `require('playwright')` resolves from the
     project directory): no page errors, `SparkRun.endless.tileAt` works, HUD hidden in classic and shown in
     endless. For an announcement, read `#announcer` text after the event.
- After any fix, re-run the full check list, not only the failing case. M15 attempt 2 and M16 attempt 2 each
  reported a targeted fix as done without the full list.
- Tool friction: chained Bash commands (`a && b`, `;`-joined greps, `echo "exit $?"`, `$(npm root -g)` prefixes,
  heredocs with quotes) were flagged for approval in M16 and M17. Use one operation per Bash call and write
  scripts with the Write tool. Keep scripts out of the project directory.
