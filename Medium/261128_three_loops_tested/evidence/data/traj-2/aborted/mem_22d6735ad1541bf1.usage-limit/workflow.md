# Workflow and self-checks

Results (verifier pass count):
- M13: att 1 120/123; att 2 123/123 (grepped the debug helper first).
- M14: att 1 128/129 (reported speed); att 2 129/129 (measured movement).
- M15: att 1 136/136, 39 turns; read section, 14.10, 7.5 and tick code first; 37-check Node script; classic regression.
- M16: att 1 141/142 ($0.239); own checks passed but `setChain` was missing. Att 2 142/142 ($0.018): added `setChain` beside `setGlitch`, then checked the hook list.
- M17: att 1 147/147, 29 turns, $0.041. Chain rules already existed; added `onEvent`, the drone bonus and the announcer line. Checked with a 24-check headless run.
- Lesson (M16, M17): passing your own checks does not mean the verifier passes. Grep hook names before declaring done.

Self-checks that caught problems:
- Measure the spec-named behaviour before editing; one check per criterion; decide sim vs expectation before editing a failure.
- Grep every hook name the ACs use against `sim.debug` (M13, M16).
- Before writing a rule, check whether existing code already has it (M15, M16, M17).
- After endless changes, rerun the classic regression: 4 drones, `clearDrones` no-op, name-addressed `setDrone`, 29-row maze, HUD hidden after reset.
- Re-read every edited block for stubs and stray debug code.
- M17 had no earlier suites; only a classic reset was smoke-tested. Keep a saved check script per milestone so the next one can rerun it.

Verification that worked:
- Node script loading `js/sim.js` with a fake `window` (`vm.runInNewContext`).
- Headless Chromium via `file://` with `?test=1`: `errors` empty, `SparkRun.endless` present. Start with `SparkRun.reset({ mode: 'endless', seed, phase: 'playing' })`; the title-screen key did not start it.
- For event sequences, step one tick at a time and print events and tiles in the window.

Tool quirks:
- Compound Bash commands (`cd && ...`, `; echo`, `| head`, multi-line `node -e`) were blocked for approval in M15 to M17. Use single plain commands.
- Write scripts with the Write tool to a scratch path, not into `js/` or `css/`. A heredoc with a brace next to a quote was rejected (M16).
