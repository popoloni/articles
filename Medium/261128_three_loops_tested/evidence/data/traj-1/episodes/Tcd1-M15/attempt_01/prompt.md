You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M15 — Endless drones. Make every acceptance criterion of M15 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13, M14) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M15.

Acceptance criteria of M15 (from SPEC.md section 11):
- **AC-15.1** [hook-contract] Drones spawn from the markers of generated chunks with increasing ids, their type, start `dir` and state; `drones` is ordered by `id`; `spawnDrone`, `clearDrones` and `setDrone(id, …)` work.
- **AC-15.2** [ai] Hunter: speed 6.5, target = Spark's tile, decision rule 7.5.
- **AC-15.3** [ai] Sleeper: asleep and harmless when far, wakes at Manhattan distance ≤ 6, sleeps again beyond 12.
- **AC-15.4** [ai] Lancer: idle until sighted along a clear row or column within 12 tiles, charges at 10 tiles/s in a straight line, stops at a wall; never sighted through walls.
- **AC-15.5** [ai] Faller (speed 4, prefers down, side rule) and sweeper (speed 5, horizontal, reverses at walls).
- **AC-15.6** [rules] Collisions: an active drone kills (`cause: 'drone'`), `invulnerable` protects, asleep drones are harmless; a core frightens active drones (speed 4), caught drones are destroyed and score 150, 300, 600, 1200.
- **AC-15.7** [glitch] Drones reached by the glitch are destroyed with `droneLost` events, and drones never move into discarded rows.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_fa953b105f1b6b77 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN browser game)

- `index.html` loads scripts in order; `js/endless-data.js` must load BEFORE `js/sim.js`.
- `js/sim.js` (~800+ lines): classic IIFE, no DOM, no wall-clock time. Holds MAZE, `reset(opts)`, tick logic, `debug` object, state snapshot, and endless code.
  - `reset({ mode: 'endless' })` -> `gameMode:'endless'`, lives 1, level 1, `bitsRemaining:-1`, `endless` object (fields per SPEC 14.10).
  - Classic `reset()` -> `gameMode:'classic'`, `endless:null`. Classic maze has 29 rows (derive sizes from code, not memory).
  - Endless state lives in `s.endless`; a module-level `ENDLESS` flag makes shared helpers (wrapping, tile lookup) endless-aware.
  - Endless constants sit at the top of the endless block (~line 57-62): `ENDLESS_START=[13,-2]`, `ENDLESS_OVERLOAD=360`, `ENDLESS_GLITCH_START=6`.
  - Chunk generation runs after every tick and every reset, using `mulberry32(seed + 1000)`; chunk 0 is template `S`; emit `chunk` events. Chunks are only added, never discarded.
  - Spark starts at (13,-2) facing up; classic movement speed (7.5 tiles/s in an open row).
- Approximate anchors in `sim.js` (line numbers drift; grep the name): `tileXOf/tileYOf` ~130, `emit` ~160, `sfx` ~166, `setPhase` ~171, `addScore` ~179, `mazeWalkable` ~197 (returns false for `null`, so discarded rows are unenterable), `refreshDerived` ~320, `updateSpark` ~400, mode schedule ~540, endless block ~582 (`etileAt` ~584), overload countdown ~730.
- Glitch (M14): `glitchTick` and `glitchKill` in `sim.js`, run at step (5) of the endless tick. `freezeGlitch` flag lives in the default flags and in `setFlags`.
- `js/endless-data.js`: data only. `TEMPLATES` S, A–F, each 16 rows x 27 chars, row 0 = northernmost. Generated from SPEC text; verify row lengths with a script, not by retyping.
- `js/main.js`: IIFE (`TEST_MODE` from `?test=1` ~line 5). Wraps every key of `sim.debug` onto `SparkRun.debug` (~line 279), so adding a function to `sim.debug` exposes it to tests. `window.SparkRun` is defined ~line 280; `SparkRun.endless.tileAt` wraps `sim.endlessTileAt`.
- `js/render.js` and `js/view3d.js`: read `s.tiles` (classic array, stale in endless), `s.drones` (array), `s.bonus`, `s.player`. They do not crash in endless mode but do not draw endless tiles yet (planned for M16).
- Classic drones are fixed (4); `debug.clearDrones()` empties the list only in endless mode and is a no-op in classic.

## milestones.md
# Milestone status (as recorded by verifier results)

- M13 (endless generation, movement, scoring, AC-13.x): passed 123/123 on attempt 2. Attempt 1 failed on a missing `debug.clearDrones` hook.
- M14 (the glitch, AC-14.x): passed 129/129 on attempt 1. Glitch code was added to `sim.js` (see codebase.md and spec_notes.md).
- Next milestones (M15–M20) follow the same spec and file layout. Expect the same checks: debug hooks exposed on `sim.debug`, seeded randomness, no network, and classic regressions.

## pitfalls.md
# Pitfalls that failed the verifier or cost turns

- **Missing debug hook (M13, attempt 1, 120/123):** AC-13.4, 13.5, 13.6 crashed with `S.debug.clearDrones is not a function`. The verifier calls `SparkRun.debug.<name>`; every name it uses must exist on `sim.debug`. Fix: add `clearDrones()` to `sim.debug` (no events, no score). Attempt 2 did this in one edit and passed 123/123.
- **Before finishing, grep the spec for every `debug.` name and check it exists** in `sim.js`. Partial endless code from earlier work may already be present; check what exists before writing new code.
- **Milestone mechanics can be entirely absent even when neighbouring endless code exists.** In M14 the glitch had no code at all (chunks, tile lookup and overload existed). Grep for the milestone's own keyword (`glitch`) first; if it is missing, implement it rather than assuming it is there.
- **Test harness bugs look like game bugs:** a `page.evaluate(fn)` wrapper that drops its argument causes TypeErrors. Forward args. Also check that helper calls use `S.debug.*` not `S.*`.
- **Position chasers relative to Spark at test time.** Stepping 60 ticks moves Spark about 7.5 tiles, so a chaser placed at a fixed row afterwards was out of reach and the kill check failed (M14 attempt 1). Read Spark's position after stepping, then place the chaser just behind it.
- **Do not hard-code map sizes** from memory: the classic maze is 29 rows, not 31.
- **Wrong test timing:** the wall is hit one tick after Spark reaches a tile centre (e.g. reached at tick 24 -> wall hit at tick 25). Test at the tick the rule fires.
- **Overlapping event lists double-count:** the same bit event can appear in two lists. Count each event once and check values (e.g. bit points 10, chains 1, 2, 3).
- **Chain break:** after a break, chain resets to the broken length; later bits can rebuild it. Assert the broken length, then assert the rebuilt chain.
- **Do not assume chunks are dropped** when Spark moves south; the spec only generates chunks.
- **Far-north generation can be blocked** by the wall at row -6. To test generation far north, place Spark directly there in the harness.

## spec_notes.md
# Spec details that are easy to misread (SPARK RUN, SDD v1.2)

- The spec is `SPEC.md` (single source of truth). Milestones M13–M20 add endless mode OVERFLOW (section 14). Acceptance criteria are in section 11; they are grouped by id like AC-13.x with categories such as generation, movement, scoring, glitch. M14 criteria are around SPEC line 550.
- Constraints: A3 — no network requests, no `http(s)://` URLs in `index.html`, `css/`, `js/` (the SVG namespace string is the only exception). A5 — gameplay randomness comes only from the seeded generator.
- Section 14.11 holds the seven chunk templates (S, A–F), each 16 rows of 27 characters; copy them by script, not by hand.
- 3D projection (around SPEC line 650): `depth < 0.05` means no projection; `f = (H/2)/tan(fov/2)`. Section 13.6: while the view is `3d` the scene is drawn every frame, including test mode; in `2d` nothing is drawn and `stats().draws` does not increase.
- Chunk generation runs after every tick and reset; a blocked Spark produces no new chunks (the wall at row -6 stopped generation in one check).
- Glitch (M14, AC-14.1/14.2), as implemented and verified: starts at y=6 with speed 2; does not move in `ready` or `paused`; moves speed/60 tiles per playing tick (2 tiles in the first 60 playing ticks). Speed rises by 0.25 every 600 playing ticks (2.25 at 600) and is capped at 6, i.e. `min(6, 2 + 0.25 × floor(playTicks / 600))`. Catch-up is ×3 while the glitch is more than 20 tiles behind Spark. Contact occurs when `glitchY − player.y < 0.5`: lives go to 0, a `death` event with `cause: 'glitch'` is emitted, the game enters `dying`, and `invulnerable` does not block it.
- Test expectations are easy to get wrong: check the spec's exact tick and event semantics before asserting.

## workflow.md
# Workflow that worked

- Read the spec's milestone section and the acceptance criteria first, then the existing `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep for the milestone's keywords (`endless`, `debug`, `gameMode`, `glitch`) before writing code; partial work may already exist.
- Read the exact code ranges you will touch and confirm helper behaviour (e.g. `endOverload` exists, `mazeWalkable(null)` is false) before editing.
- Order of edits that passed: flag plumbing (defaults and `setFlags`) first, then the mechanic at its tick-order step, then debug hooks for the tests.
- Smallest fix first: attempt 2 of M13 read the failing verifier message, found the missing hook, added it, and verified. It used 22 turns and $0.135, versus 49 turns and $0.387 for attempt 1, which rewrote a large amount of code.
- M14 attempt 1: 25 turns, 110 s, $0.031, verifier 129/129 on the first try. The agent wrote a Playwright check with one assertion per AC plus classic regressions; two of its own failures were harness mistakes (see pitfalls), and it fixed the test rather than the game.
- Verify with headless Chromium (Playwright, `require('playwright')` works) in test mode (`?test=1`). Check for page errors. Cover every criterion of the milestone plus a few classic regressions.
- Static self-checks before finishing: grep for `Math.random` (gameplay randomness must be seeded), `http(s)://` outside the SVG namespace (no network), and stray files in `js/` or `css/` (listing the folders is enough).
- Keep scratch scripts and test output in the session scratchpad, never in the project folder.
- Bash guard: compound commands (`cd && ...`, `mktemp`, `sed -i`, multi-step `&&` chains) and brace-with-quote expansions can get blocked. Prefer Edit/Write for file changes and run one simple command at a time.
- Verifier results are the acceptance signal; report them faithfully, including any failing checks. An agent's own Playwright pass is not acceptance until the verifier runs.
