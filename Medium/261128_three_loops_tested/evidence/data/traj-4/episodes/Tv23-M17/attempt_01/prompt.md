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

Memory store mem_36a79a8bf78f14c0 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (M13+)

Layout (plain HTML/CSS/JS, no build, no external URLs, no Math.random, no eval/new Function):
- index.html loads with `defer`, in order: js/endless.js, js/sim.js, js/audio.js, js/render.js, js/view3d.js, js/main.js.
- index.html holds the HUD. `#hud-chain` and `#hud-distance` were added in M16; main.js shows them in endless and hides them in classic.
- css/style.css: `[hidden]` and `hud-*` rules. Grep it, do not read it whole.
- js/sim.js (~1150 lines at M16 start; grep, then read in ranges): pure simulation. Holds MAZE, state `s`, `tickOnce()`, `refreshDerived()`, `updateDrone`, `chooseDir` (drone turn rule, spec 7.5), `startOverload`, `checkCollisions`, `die(cause)`, `ensureChunks`, `endlessTick`, the public API (`reset`, `step`, `input`, `getState`, `setFlags`, `tileAt`), and a `debug` object near the end.
- Tiles: classic reads `s.tiles` (set from MAZE in reset, ~sim.js:211). Endless tiles live in `s.endless.grid`, indexed by `-y`.
- js/main.js: test hook. It wraps every `sim.debug` key automatically, so a new debug method needs no main.js change. HUD text and show/hide also live here.
- js/endless.js: `TEMPLATES` (S, A–F; 27 cols x 16 rows, row 0 first), mulberry32, chunk rule. Exported as `window.SparkEndless`.
- js/render.js (2D, ~280 lines, rewritten in M16) and js/view3d.js (3D, ~217 lines) read sim state only. Drone colours are keyed by `d.name` in both. Unknown names draw without colour, so add an entry for each new drone name. Grep for `name` since line numbers moved in M16.

Endless mode (spec section 14):
- `reset({mode:'endless'})`: gameMode 'endless', lives 1, Spark at (13,-2) facing up, topRow -47, chunks ['S','A','B']. Chunk 0 is S; chunks j>=1 use mulberry32(seed+1000).
- Classic reset: gameMode 'classic', endless null.
- tileAt: row -47 generated, row -48 null, y>0 null. No tunnel wrap in endless.
- `endlessTick()` order (14.4): Spark, drones, collisions, overload, glitch. Keep it.
- Debug helpers (14.10): setGlitch(y), setChain(n) (no-ops in classic); setFlags({freezeGlitch}) stops the glitch but it still kills on contact; debug.clearDrones() (no-op in classic).
- debug.spawnDrone(type, x, y, dir?) returns the id. debug.setDrone(id, props) dispatches on id in endless mode. getState().drones has `id` in endless only. See drones.md.

Endless camera and views (M16):
- 2D: endless `viewTop = player.y − 20`; classic view is unchanged. Tiles are drawn at their world rows.
- 3D: endless `top` target is (13, 30, pz − 6), fov 50. The camera snaps on reset, then glides.
- Glitch: every pixel south of the glitch front is red-dominant in 2D. 3D has a red glitch quad.

Overload: endless ticksLeft is 360 (classic uses overloadDuration(level)); `flashing` when ticksLeft <= 120. Endless drones reuse the same overload code.

Glitch (M14, 14.2–14.3):
- State in `s.endless` (`glitchY: 6`, base speed 2, near sim.js:656). Moves in `endlessTick()`.
- Catch-up ×3 while glitchY − player.y > 20. `glitchSpeed` must report the effective value (base × mult) for that tick.
- `die('glitch')` sets `s.lives = 0` (~sim.js:533), ignoring `invulnerable`.

## drones.md
# Endless drones (M15, spec 7.5 and 14.5; colours M16)

Spawning:
- Generating a chunk spawns one drone per marker H, L, Z, F or W, scanning row 0 first, left to right.
- Ids start at 1 per game and increase. Keep `drones` sorted by id.
- Start states and dirs follow the 14.5 table; a sleeper starts `asleep`.

Behaviour:
- Turns follow the 7.5 rule (`chooseDir`): walkable neighbours, excluding the reverse of the current dir.
- Hunter targets Spark through the same rule. Sleeper wakes by a Manhattan-distance rule (threshold in the spec's drone AI section).

Colours (M16):
- Endless names seen so far: hunter, lancer, sleeper, faller, sweeper. Each needs a colour entry in both render.js (2D) and view3d.js (3D).
- An asleep drone draws in #475569 (2D).

Hooks and tests:
- Address endless drones by id (setDrone(id, props)), not by name.
- To test a collision, put the drone on Spark's tile. A drone next to a pinned Spark walks away.

Classic path: drone names hunter, scout, pincer, drifter. Keep unchanged. Check that classic after endless equals a fresh classic reset.

## milestones.md
# Milestone status (from the sessions)

- M13 (endless world, spec 14): done. Attempt 2 passed 123/123. Attempt 1 passed 120/123 (missing `debug.clearDrones`).
- M14 (glitch, spec 14.1–14.4): done. Attempt 2 passed 129/129 after `glitchSpeed` reported the effective ×3 speed. Attempt 1 reached 128/129 and wrongly claimed M14 already passed.
- M15 (endless drones, spec 7.5 and 14.5): done. Attempt 1 passed 136/136 on the first try. Added chunk-marker spawning, hunter and sleeper AI, `debug.spawnDrone`, id-keyed `setDrone`. See drones.md.
- M16 (endless views, spec section "M16 — Endless views", six ACs): done. Attempt 1 passed 142/142 (about 23 turns, $0.095). Added 2D viewTop, 3D endless camera, glitch rendering, endless drone colours, and the HUD chain and distance readouts. The agent ran its own checks against the six ACs but did not rerun earlier milestone suites.
- Carry forward: build on `endless.js` and `endlessTick()`. Keep endless and classic paths separate. Test endless drones by id.
- M17–M20: no session records yet. The spec (SDD v1.2) defines M13–M20. Check the code for what is already implemented before editing.

## pitfalls.md
# Pitfalls that failed the verifier or cost attempts

Most failures came from a wrong expectation in the agent's own checks, not from the game. This recurred in M13, M14 and M15 (items 1, 4, 5). Derive each expected value from the spec rule and the actual maze or state.

1. Missing debug hook (M13 attempt 1: 120/123). The verifier called `S.debug.clearDrones`, which did not exist, and AC-13.4–13.6 failed. Rule: list every hook name in the spec's test-hook section, and call each one through `S.debug.<name>` (or the public API) in a check. Do not trust a code read.

2. Template parser off by one: every template showed DIFF. Fix: find the "Template `X`:" line, skip past the opening fence, then read until the closing fence. Check 27 columns and 16 rows each.

3. Derived values must match the tick (M14 attempt 1: 128/129). `glitchSpeed` reported base speed 2 instead of the ×3 value. Rule: any speed or distance field in getState must be the value the tick applied.

4. Self-check passed but the verifier failed (M14 attempt 1). The executor declared M14 done from its own Node checks. Rule: check each AC's exact observable field before claiming completion.

5. Harness mistakes in M15 attempt 1 (all four failing checks were harness errors):
   - Called `S.clearDrones` instead of `S.debug.clearDrones`.
   - Expected a hunter to reach a pinned Spark from one tile away. Place it on Spark's tile.
   - Expected a faller to ignore the wall below it. Work the 7.5 rule step by step against the maze.
   - The glitch crept up through earlier sections and killed Spark. Reset fresh before each section.

6. Maze and timing: check the maze before asserting a tile (e.g. (1,0) is `.`, not a wall). A wall at (13,-6) stops Spark at y=-5. At 7.5 tiles/s, measure 1 tile over 8 ticks. Freeze the glitch (`freezeGlitch`) for speed tests; long runs let it catch Spark.

7. Full-file rewrite caused a classic regression (M16). render.js was rewritten whole, and the classic bit loop began reading the static MAZE, so eaten bits reappeared. Fix: read `s.tiles` for classic and `s.endless.grid` for endless. Rule: prefer targeted Edits to rewrites, and after any rewrite, diff classic output against a fresh classic run.

8. Wiring HUD elements that index.html lacks (M16). `#hud-chain` and `#hud-distance` did not exist. Rule: before wiring main.js to an element id, grep index.html for it, and add the markup if missing.

9. Earlier suites not rerun (M16). The agent ran only its own milestone checks and said so. The verifier still passed, but the classic-after-endless diff and the 3000-tick classic comparison are the guard against regressions. Run them on every milestone.

## workflow.md
# Workflow that worked

Reading the spec:
- SPEC.md is about 73 KB. Never `cat` it. Run `grep -n '^#'`, then read only the needed sections with `sed -n` line ranges:
  - M13: 3 and 14, plus AC-13.x and AC-20.4.
  - M14: 14 and the AC-14.x block.
  - M15: 6 (test hook), 7.5 (drones), 14.4–14.5.
  - M16: the "M16 — Endless views" section (AC-16.x).
- Map each `AC-n.m` to the code it touches, and note the exact observable field and whether it is base or effective.

Finding code cheaply:
- Grep for names first (e.g. `viewTop|glitch|hud-|gameMode|endless`), then read in ranges. M16 used `wc -l` and grep, then `sed -n` ranges, and finished in 23 turns at $0.095. M15 read sim.js in 150–250 line chunks for 42 turns at $0.288. M14 attempt 2 cost $0.014.

Editing:
- Make targeted edits. Keep the classic path unchanged; guard new logic with `gameMode === 'endless'`.
- Put new static data in its own js file, loaded from index.html.
- Use the Edit tool. A `sed -i` compound command needed approval in M15.
- Avoid whole-file Write rewrites of render.js or sim.js (see pitfalls 7).

Self-checks that caught real problems:
- Node script that loads the real js with a stub `window`. Use `window.SparkSim.create` for sim checks; `window.SparkRun` exists only in the page.
- Headless browser check (Playwright) against index.html over file://: one check per AC reading the real pixel or field, plus HUD shown in endless and hidden in classic, and no page errors.
- Probe in `playing`: `reset({mode:'endless', seed:1, phase:'playing'})`. A reset in `ready` does not move the glitch or Spark.
- Fresh reset per section. Stress: 20,000 ticks per mode with no exceptions.
- Classic-after-endless diff, and 3000 classic ticks compared with a fresh run.
- Static greps: no `https?://` outside SVG, no `Math.random`, no `eval`/`new Function`.
- Before reporting done, run a verifier-style check of every AC in the milestone, and rerun earlier milestones' checks.

Tooling:
- Heredocs with quotes and braces were rejected. Write scripts with the Write tool, then run `node <file>` as a single command. Keep check scripts out of the game's source files.
- Compound bash commands (`&&`, `;`, pipes, `cd`) trigger approval.
