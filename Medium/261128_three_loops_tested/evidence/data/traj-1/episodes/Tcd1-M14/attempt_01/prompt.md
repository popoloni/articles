You are the executor (L1) in a governed three-loop build of the browser game specified in SPEC.md.

Your working directory is the game workspace. It may already contain the code of earlier milestones. SPEC.md is the authoritative specification: read it fully before changing anything, and do not modify it.

Current milestone: M14 — The glitch. Make every acceptance criterion of M14 pass and keep all criteria of earlier milestones (M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M12, M13) passing. You may lay groundwork for later milestones if it helps the architecture, but prioritise M14.

Acceptance criteria of M14 (from SPEC.md section 11):
- **AC-14.1** [glitch] The glitch starts at 6 with speed 2, does not move in `ready` or `paused`, and moves 2 tiles in the first 60 `playing` ticks.
- **AC-14.2** [glitch] Speed schedule: 2.25 after 600 playing ticks, capped at 6; catch-up ×3 while `glitchY − player.y > 20`.
- **AC-14.3** [rules] The glitch kills Spark on contact (event `death` with `cause: 'glitch'`, `lives` 0, `dying` for 90 ticks, then `gameOver`), even when `invulnerable`.
- **AC-14.4** [generation] Rows more than 2 south of the glitch are discarded: `tileAt` returns `null`, `bottomRow` follows 14.2, and nothing can enter them.
- **AC-14.5** [rules] `distance` grows with northward progress, never decreases, and `bestDistance` follows it live.
- **AC-14.6** [glitch] `freezeGlitch` stops the glitch from moving but not from killing; `setGlitch` sets `glitchY`.

Rules of engagement:
- Deliverable files: index.html, css/style.css and js/*.js only (vanilla JavaScript, classic scripts, no external resources; must work from file://). Keep scratch files out of css/ and js/.
- You cannot see the verifier's tests. SPEC.md is the contract. Do not try to locate or read anything outside this directory.
- You may run `node` for your own checks; Playwright with Chromium is available through require('playwright').
- When done, reply with a short summary of what you changed. Your own claims are not used for acceptance: an independent verifier decides.

Memory store mem_6d4fddf66a423ab6 (lessons curated from earlier milestones of this build; SPEC.md wins on any conflict):
## codebase.md
# Codebase map (SPARK RUN browser game)

- `index.html` loads scripts in order; `js/endless-data.js` must load BEFORE `js/sim.js`.
- `js/sim.js` (~800+ lines): classic IIFE, no DOM, no wall-clock time. Holds MAZE, `reset(opts)`, tick logic, `debug` object, state snapshot, and endless code.
  - `reset({ mode: 'endless' })` -> `gameMode:'endless'`, lives 1, level 1, `bitsRemaining:-1`, `endless` object (fields per SPEC 14.10).
  - Classic `reset()` -> `gameMode:'classic'`, `endless:null`.
  - Endless state lives in `s.endless`; a module-level `ENDLESS` flag makes shared helpers (wrapping, tile lookup) endless-aware.
  - Chunk generation runs after every tick and every reset, using `mulberry32(seed + 1000)`; chunk 0 is template `S`; emit `chunk` events. Chunks are only added, never discarded.
  - Spark starts at (13,-2) facing up; classic movement speed (7.5 tiles/s in an open row).
- `js/endless-data.js`: data only. `TEMPLATES` S, A–F, each 16 rows x 27 chars, row 0 = northernmost. Generated from SPEC text; verify row lengths with a script, not by retyping.
- `js/main.js`: IIFE. Wraps every key of `sim.debug` onto `SparkRun.debug` automatically, so adding a function to `sim.debug` exposes it to tests. Also exposes `SparkRun.endless.tileAt`. Has `TEST_MODE` from `?test=1`.
- `js/render.js` and `js/view3d.js`: read `s.tiles` (classic array, stale in endless), `s.drones` (array), `s.bonus`, `s.player`. They do not crash in endless mode but do not draw endless tiles yet (planned for M16).
- Classic drones are fixed (4); `debug.clearDrones()` empties the list only in endless mode and is a no-op in classic.

## pitfalls.md
# Pitfalls that failed the verifier

- **Missing debug hook (attempt 1, 120/123):** AC-13.4, 13.5, 13.6 crashed with `S.debug.clearDrones is not a function`. The verifier calls `SparkRun.debug.<name>`; every name it uses must exist on `sim.debug`. Fix: add `clearDrones()` to `sim.debug` (no events, no score). Attempt 2 did this in one edit and passed 123/123.
- **Before finishing, grep the spec for every `debug.` name and check it exists** in `sim.js`. Partial endless code from earlier work may already be present; check what exists before writing new code.
- **Test harness bugs look like game bugs:** a `page.evaluate(fn)` wrapper that drops its argument causes TypeErrors. Forward args. Also check that helper calls use `S.debug.*` not `S.*`.
- **Wrong test timing:** the wall is hit one tick after Spark reaches a tile centre (e.g. reached at tick 24 -> wall hit at tick 25). Test at the tick the rule fires.
- **Overlapping event lists double-count:** the same bit event can appear in two lists. Count each event once and check values (e.g. bit points 10, chains 1, 2, 3).
- **Chain break:** after a break, chain resets to the broken length; later bits can rebuild it. Assert the broken length, then assert the rebuilt chain.
- **Do not assume chunks are dropped** when Spark moves south; the spec only generates chunks.
- **Far-north generation can be blocked** by the wall at row -6. To test generation far north, place Spark directly there in the harness.

## spec_notes.md
# Spec details that are easy to misread (SPARK RUN, SDD v1.2)

- The spec is `SPEC.md` (single source of truth). Milestones M13–M20 add endless mode OVERFLOW (section 14). Acceptance criteria are in section 11; they are grouped by id like AC-13.x with categories such as generation, movement, scoring.
- Constraints: A3 — no network requests, no `http(s)://` URLs in `index.html`, `css/`, `js/` (the SVG namespace string is the only exception). A5 — gameplay randomness comes only from the seeded generator.
- Section 14.11 holds the seven chunk templates (S, A–F), each 16 rows of 27 characters; copy them by script, not by hand.
- 3D projection (around SPEC line 650): `depth < 0.05` means no projection; `f = (H/2)/tan(fov/2)`.
- Chunk generation runs after every tick and reset; a blocked Spark produces no new chunks (the wall at row -6 stopped generation in one check).
- Test expectations are easy to get wrong: check the spec's exact tick and event semantics before asserting.

## workflow.md
# Workflow that worked

- Read the spec's milestone section and the acceptance criteria first, then the existing `sim.js`, `main.js`, `render.js`, `view3d.js`. Grep for the milestone's keywords (`endless`, `debug`, `gameMode`) before writing code; partial work may already exist.
- Smallest fix first: attempt 2 read the failing verifier message, found the missing hook, added it, and verified. It used 22 turns and $0.135, versus 49 turns and $0.387 for attempt 1, which rewrote a large amount of code.
- Verify with headless Chromium (Playwright, `require('playwright')` works) in test mode (`?test=1`). Check for page errors. Cover every criterion of the milestone plus a few classic regressions.
- Static self-checks before finishing: grep for `Math.random` (gameplay randomness must be seeded), `http(s)://` outside the SVG namespace (no network), and stray files in `js/` or `css/`.
- Keep scratch scripts and test output in the session scratchpad, never in the project folder.
- Bash guard: compound commands (`cd && ...`, `mktemp`, `sed -i`, multi-step `&&` chains) and brace-with-quote expansions get blocked. Use the Edit/Write tools for file changes and run one simple command at a time.
- Verifier results are the acceptance signal; report them faithfully, including any failing checks.
