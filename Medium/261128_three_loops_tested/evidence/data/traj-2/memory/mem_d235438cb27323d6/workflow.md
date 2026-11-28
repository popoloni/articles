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
