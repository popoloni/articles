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

Memory store mem_2893046aab0a286b (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# SPARK RUN codebase (browser game, plain JS, no build)

Paths are relative to the project root. Line numbers drift: grep for names.

- `js/sim.js`: pure simulation, no DOM, no wall clock. One IIFE, `'use strict'`. Holds TEMPLATES, `mulberry32`,
  `POWER_TYPES` / `DEFAULT_LOADOUT` (~61), `emit(type, details)`, `die(cause)`, `chaseTarget` (~414, classic),
  `computeTarget` (~432), `refreshDerived` (~439), `chooseDir` (~555), `reset(opts)` (~1040),
  `tickOnce` (~1115, `switch (s.phase)`), `getState`, `key(code)`, `debug` object (~1283).
  `ORDER` = up, left, down, right: the tie-break order for equal-distance drone choices.
- Endless block starts at `// ---- endless world (section 14) ----` (~700): `validLoadout` (~146), `eatBit`
  (~156), power-up code (~760-930), `ensureChunks`, `eChaseTarget` (~974), `eSight` (~1011),
  `endlessPlayingTick`, `endlessCollisions`.
- `js/main.js`: page shell, loop, input, HUD, title/game-over overlays, `window.SparkRun` hook (active with `?test=1`).
  - `SparkSim.create({onSfx, onPhase, onMute, onTick, onPowerup, ...})` (~56) wires sim hooks.
  - `announce(text)` (~30) writes `#announcer`. Called from `onPhase` and `onPowerup` (M18, capitalised type).
  - Every `sim.debug.*` key is forwarded automatically; a new debug helper needs no main.js edit.
  - `view3d` is NOT on the hook. Drive time with `SparkRun.step()`.
- `js/render.js` (2D), `js/view3d.js` (3D): endless reads `s.endless.rows` and `s.endless.pickups`.
  3D pickups: `addSprite(items, x, 0.3, y, ...)` with `PICKUP_COL[type]`.
- Events: to surface a sim event, add `hooks.onX(s)` next to `emit(...)` and pass it from main.js.
  `emit` pushes to `s.events` (capped at 50).
- HUD: `#hud-chain` and `#hud-distance` are VALUE elements; labels are sibling spans. `updateHud()` writes them.
- Phases: title, ready, playing, paused, dying, levelComplete, gameOver. `ready` lasts 120 ticks; tests
  that need `playing` should `reset` with `phase:'playing'`.
- Title screen (sim `key(code)`, `title` phase): `Enter` / `Space` start classic. `KeyE` (M19) calls
  `newEndlessGame()` (seed 1, default loadout, phase `ready`). Classic code was left untouched.

Endless mode:
- `reset({mode:'endless', seed, phase, loadout, score})` sets `gameMode:'endless'`, `lives:1`. Classic gives
  `gameMode:'classic'`, `endless:null`. Spark starts (13,-2) facing up, 7.5 tiles/s.
- Chunk 0 is template `S` with a wall at row -6, col 13. Later chunks use `mulberry32(seed + 1000)`; seed 1
  gives `ABABDFDFECAA`. Templates are 16 x 27.
- Glitch (M14): `glitchY` moves on `playing` ticks only; `die('glitch')` ignores `invulnerable`. Helpers:
  `freezeGlitch` flag, `debug.setGlitch`.
- Chains (M17, SPEC 14.6): chain increments BEFORE value `10 * (1 + floor((chain - 1) / 64))`. Overflow at 255.
  Helpers: `setChain`, `eatBits`, `setScore`, `setFlags`, `spawnDrone`, `setPlayer`.
- Drones (M15): `ensureChunks` spawns one per marker (`H` hunter, `L` lancer, `Z` sleeper, `F` faller,
  `W` sweeper). `spawnDrone` returns the id. Active drone collision calls `die('drone')`; asleep is harmless.
- Power-ups (M18, SPEC 14.7): loadout is 3 of `laser, freeze, bomb, stealth, fire, magnet`; invalid input falls
  back to `['laser','freeze','bomb']`. Pickup type = `loadout[(j + k) % 3]`. `getState().power` is
  `{type, ticksLeft}` only. `debug.givePower(type)` exists. `eSight` returns null under stealth.
- Best distance (M19): `bestDistance` is in the initial state (~282), separate from classic `highScore`.
  main.js loads it from localStorage key `sparkrun.bestDistance` at start-up, accepts only plain non-negative
  integers (`abc`, `-5`, `1.5x`, `NaN` are ignored), and saves on change and on endless game over.
- M19 overlays (main.js): title shows `OVERFLOW` with an `E` hint, plus `BEST DISTANCE n` when above 0.
  Endless game over shows `GAME OVER` and `DISTANCE n`; the announcer gets `Distance n`.
- Classic chase targets: hunter = Spark's tile; scout = Spark + 4 x dir; pincer = 2 x Spark - hunter tile.
- Endless drones have their own tick path; classic uses `updateDrone` guarded by `freezeDrones`.
- `refreshDerived` already calls `refreshEndlessDerived` in endless mode; do not call it again.

## pitfalls.md
# Pitfalls that failed the verifier or wasted attempts

1. **Missing debug functions crash the verifier.** Grep the criteria for `debug.`; each name must exist.
   `clearDrones` must no-op outside endless.
2. **Copy spec algorithms verbatim.** A rewritten `mulberry32` was rejected. Use SPEC 14.2 and the 14.6 formula as written.
3. **Generate chunks in every phase.** Call `ensureChunks()` at the end of `tickOnce`, not only in `playing`.
4. **Tests need enough ticks.** ~20 ticks never reaches the generation threshold; drive Spark north.
5. **Wall stops are not bugs.** Chunk 0's wall at row -6 stops Spark and laser beams (after 3 tiles). Check the template.
6. **Shared-code regressions.** After touching the tick loop, generator or drones, re-run classic checks: AC-1.5/1.7
   start, AC-2.1 speed (7.5 tiles in 60 ticks), AC-3.8 scatter then chase, AC-3.2/3.3/3.4 chase targets and the
   AC-3.6 tie-break. M18 attempt 1 called classic "unchanged" without target checks and missed four failures.
7. **Mode-specific fields must exist in both modes.** `getState` needs `gameMode` and `endless`; guard classic-only helpers.
8. **Idle Spark dies to the glitch in long tests.** Keep Spark ~10 tiles ahead of `glitchY` or set `freezeGlitch`.
   `invulnerable` does not stop the glitch.
9. **Every gating flag must cover both tick paths.** M15 failed AC-15.3 (135/136). Fix (136/136): skip the endless
   drone update loop under `freezeDrones`, but keep targets and collisions running.
10. **Do not duplicate `refreshEndlessDerived`.** `refreshDerived` already calls it.
11. **Check your own expectations.** Wrong checks in M15, M17, M18: a score counting the bit eaten that tick,
    `drones.length === 0` after new chunks spawn, a chain-break check on an all-bit column, a timeout test
    extended by pickups on the path. Confirm against spec and template first.
12. **`[dom]` criteria read `textContent` of the spec's named id (M16).** Put the value in that element; labels go in sibling spans.
13. **Do not rewrite renderers for one failed check (M16 attempt 1):** 30 turns, $0.117, still failed.
14. **Pixel tests and hooks.** Wait a frame after `SparkRun.step()` before sampling canvas pixels. Events need a
    page hook to be announced (M17, M18). Guard event lookups in check scripts so one throw does not hide output.
15. **Duplicate function names silently shadow each other (M18: 150/154 to 154/154).** Declarations hoist in the IIFE,
    so an endless `function chaseTarget(d)` (~974) replaced the classic one (~414), breaking AC-3.2/3.3/3.4/3.6.
    Fix: rename the endless helper (`eChaseTarget`) and its call sites. Grep `function \w+` in `sim.js` for duplicates.
16. **Timer off-by-one on pickup (M18).** The collecting tick also decremented, so `ticksLeft` read 359; SPEC says 360.
    Skip the decrement on the collection tick only. `givePower` is not a tick and must clear that skip flag.
17. **Page hook lacks some helpers (M18).** `H.setFlags` was "not a function" in a page test. Check where it is exposed.
18. **`?test=1` stops the real-time loop (M19).** Checks of real-time behaviour (Spark moving, glitch advancing)
    must load the page without the flag and read `phase`, `tick` and `glitchY` after a short wait. Use the
    `?test=1` hook for everything else. M19 passed this check in 2D and 3D on `file://` with no page errors.

## workflow.md
# Workflow that worked

Verifier history: M14 129/129, M15 136/136, M16 142/142, M17 147/147 (first attempt, 42 turns, $0.037).
M18 attempt 1: 150/154 (55 turns, $0.183). M18 attempt 2: 154/154 (39 turns, $0.045).
M19 attempt 1: 160/160 (first attempt, 20 turns, $0.021). Small shell milestones passed fastest.

- Read SPEC.md one section at a time (~73 KB). Key ranges: section 14 (endless, ~700+), 14.6 chains, 14.7
  power-ups, section 6 (hook contract, `freezeDrones`), and the current milestone's criteria. Never edit SPEC.md.
  Grep the spec for the exact words of a failing criterion and read the rule.
- Grep `js/` for the feature's words before writing code. M17, M18 and M19 found most logic already present.
  M19 grepped for the UI words (`KeyE`, `bestDistance`, `case 'title'`, `gameOver`) and found only the missing
  pieces: a key case in `sim.js` and overlay text plus persistence in `main.js`.
- Reproduce the failing line in a scratch script (session scratch directory) first. Print `getState` values
  and compare with the expected value. If a function returns an impossible value, grep `function <name>`
  for a second declaration (pitfall 15).
- Cheapest passes were minimal edits: M16 attempt 3 (15 turns), M17, M18 attempt 2, M19 attempt 1. Whole-file rewrites were worse.
- Verification after every fix, full list, not only the failing case (M15, M16, M18 attempt 1 skipped this):
  1. Node script in the scratch directory checks each criterion plus the classic regressions (pitfall 6).
     Filter output for non-PASS lines; print each check as it runs.
  2. `node --check` on each edited file in `js/`.
  3. Extract TEMPLATES: 27 wide, walls at both edges. Check `ensureChunks` against the spec sequence.
  4. Grep `js/`, `index.html`, `css/` for `Math.random`, `eval(`, `new Function`, `https?://`. Expect none
     (the SVG namespace is the only allowed `http://`).
  5. Browser smoke test on `file://` with `?test=1`: no page errors; for announcements, read `#announcer`.
     For real-time behaviour, use a page without `?test=1` (pitfall 18).
- Tool friction (M16-M19): chained Bash (`&&`, `;`, `echo "exit $?"`) and quoted heredocs needed approval.
  M19's quoted heredoc was rejected by the shell ("brace with quote character"). Use one operation per Bash call
  and write scripts with the Write tool. Writes outside the session scratch directory were denied in M18.
  `require('playwright')` did not resolve from the project directory in M18 attempt 1; M19 ran a Write-created
  script from the scratch directory, which worked.
