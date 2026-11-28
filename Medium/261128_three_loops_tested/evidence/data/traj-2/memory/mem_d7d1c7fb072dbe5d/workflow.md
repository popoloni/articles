# Workflow and self-checks

Results (verifier pass count):
- M15 att 1 136/136. M16 att 1 141/142 (own checks passed; `setChain` missing), att 2 142/142.
- M17 att 1 147/147: chain rules already existed; added `onEvent`, drone bonus, announcer line.
- M18 att 1 154/154, 37 turns: views already drew pickups, so the sim was the gap.
- M19 att 1 160/160, 26 turns: sim supplied most endless behaviour; gaps were title `KeyE` start, game-wide best distance, overlay text, `main.js` persistence.
- M20 att 1 165/165, 31 turns: verification only, no edits. Checks: 20,000-tick soak with invariants, two-fresh-page determinism, classic-after-endless comparison, `step(3600)` timing (17-28 ms vs 1.5 s), 3D render, natural pickup and big-bit timers, forced overflow, static grep.
- Lesson: passing your own checks does not mean the verifier passes. Grep hook names before declaring done.
- Lesson: when existing code already meets the ACs, verify and stop. Do not change code to show progress.

Self-checks that caught problems:
- Measure the spec behaviour before editing; decide sim vs expectation before changing a failing check.
- Grep every AC hook name against `sim.debug` (M13, M16, M18).
- Check whether existing code already has the rule (M15 to M20).
- After removing a local variable, grep the function for leftover uses.
- After endless changes, rerun the classic regression: 4 drones, `clearDrones` no-op, name-addressed `setDrone`, 29-row maze, HUD hidden after reset, Enter still starts classic (M19).
- Before calling a determinism check failed, rerun in fresh pages and diff the fields (M20).
- Re-read edited blocks for stubs and debug code. Save a check script per milestone.

Verification that worked:
- Node script loading `js/sim.js` with a fake `window` (`vm.runInNewContext`).
- Headless Chromium via `file://` with `?test=1`; start with `SparkRun.reset({ mode: 'endless', seed, phase: 'playing' })`. For title flow use the `KeyE` path (M19).
- Step one tick at a time to debug event sequences.
- Static grep over `*.html`, `*.css`, `js/*.js` for `Math.random`, `eval`, `new Function`, `http(s)://`, `@import`, `url(` (M20: none).

Tool quirks:
- Compound Bash (`cd && ...`, `; echo`, pipes, multi-line `node -e`, heredocs) needed approval or was blocked in M15 to M19. Use single plain commands, Edit, or Grep. M20 single `node script.js` runs worked.
- Write check scripts with the Write tool into the scratch directory, not into `js/` or `css/`.
