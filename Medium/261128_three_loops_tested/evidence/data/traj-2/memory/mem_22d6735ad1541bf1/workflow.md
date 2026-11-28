# Workflow and self-checks

Results (verifier pass count):
- M15 att 1 136/136: read section, 14.10, 7.5 and tick code first; classic regression.
- M16 att 1 141/142: own checks passed but `setChain` was missing. Att 2 142/142.
- M17 att 1 147/147: chain rules already existed; added `onEvent`, drone bonus, announcer line.
- M18 att 1 154/154, 37 turns, $0.139: views already drew pickups, so the sim was the gap. Checked with a 40-check Node script, a headless load (no errors, hook present) and an unfrozen 600-tick soak.
- Lesson: passing your own checks does not mean the verifier passes. Grep hook names before declaring done.

Self-checks that caught problems:
- Measure the spec behaviour before editing; decide sim vs expectation before changing a failing check.
- Grep every AC hook name against `sim.debug` (M13, M16, M18).
- Check whether existing code already has the rule (M15 to M18).
- After removing a local variable, grep the function for leftover uses (M18 found none).
- After endless changes, rerun the classic regression: 4 drones, `clearDrones` no-op, name-addressed `setDrone`, 29-row maze, HUD hidden after reset.
- Re-read edited blocks for stubs and debug code. Save a check script per milestone.

Verification that worked:
- Node script loading `js/sim.js` with a fake `window` (`vm.runInNewContext`).
- Headless Chromium via `file://` with `?test=1`; start with `SparkRun.reset({ mode: 'endless', seed, phase: 'playing' })`. The title key did not start endless.
- Step one tick at a time to debug event sequences.

Tool quirks:
- Compound Bash (`cd && ...`, `; echo`, pipes, multi-line `node -e`) needed approval or was blocked in M15 to M18. Use single plain commands or the Grep tool.
- Write scripts with the Write tool to a scratch path, not into `js/` or `css/`.
