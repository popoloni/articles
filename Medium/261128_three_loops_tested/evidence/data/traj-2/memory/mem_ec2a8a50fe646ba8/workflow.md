# Workflow and self-checks

Results:
- M13: att 1 120/123; att 2 123/123 (grepped the named debug helper first).
- M14: att 1 128/129 (reported speed); att 2 129/129 (measured movement, changed one thing).
- M15: att 1 136/136, 39 turns. Read section, 14.10, 7.5, tick code first; one Node script of 37 checks; classic regression; headless check.
- M16: att 1 141/142, 31 turns, $0.239. Own headless checks all passed, but `S.debug.setChain` was missing, so AC-16.6 failed. Att 2 142/142, 21 turns, $0.018. Started from code that already had most of M16; added `setChain` next to `setGlitch`, then checked the hook list.
- Lesson: att 1 skipped the hook-name grep. Passing your own checks does not mean the verifier passes. Grep hook names before declaring done.

Self-checks that caught problems:
- Measure the spec-named behaviour before editing; one check per criterion; decide sim vs expectation before editing a failure.
- Grep every hook name the ACs use against `sim.debug` (M13, M16).
- Before reimplementing a rule, check whether existing code already has it (M15 reused the classic chooser for 7.5; M16 reused endless state and `endlessTileAt`).
- After endless changes, rerun the classic regression: 4 drones, `clearDrones` no-op, name-addressed `setDrone`, 29-row maze, HUD hidden after reset.

Verification that worked:
- Node script loading `js/sim.js` with a fake `window` (`vm.runInNewContext`).
- Headless Chromium via `file://` with `?test=1`: `errors` empty, `SparkRun.endless` present. Start endless with `reset({ mode: 'endless', seed, phase: 'playing' })`; the title-screen key did not start it.

Tool quirks:
- Write scripts with the Write tool using absolute scratch paths; heredocs with a brace next to a quote were rejected.
- Compound commands (`cd ... && ...`, `; echo`, `| head`, multi-line `node -e` edits) needed approval or were blocked in M15 and M16. Use single plain commands, or Edit the script and run it once.

Process:
- Fix the failing criterion's hook first, then rerun the full set.
- Re-read edited blocks; remove stray debug flags, no-op lines and stubs before finishing (M14, M15).
