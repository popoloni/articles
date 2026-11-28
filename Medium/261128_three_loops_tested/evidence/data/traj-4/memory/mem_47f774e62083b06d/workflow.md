# Workflow that worked for milestone work

Results: M14 129/129; M15 a02 136/136; M16 a02 142/142; M17 a01 147/147; M18 a01 154/154 (47 turns, $0.206);
M19 a01 160/160 (30 turns, $0.033); M20 a01 165/165 (32 turns, $0.033, no code changes). Costlier runs (M13 a01,
M15 a01, M16 a01) started from harness or missing-name bugs.

1. Read the SPEC.md sections for the milestone, then the workspace. Most of a milestone may already exist (M17, M18, M20).
   Map each AC to code and look for gaps; don't rewrite. If nothing fails, verify and stop.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap (missing name, crash,
   wrong value, unhonoured flag, effect never fired). Fix only those first.
3. Before the self-check, grep the spec for every `debug.` / `SparkRun.` name and each announcement or HUD effect; confirm
   each exists and fires. For anything drawn, confirm the renderer's input object carries it.
4. Small, targeted Edits. Keep classic unchanged. Run `node --check` on each changed JS file.
5. Self-check: one script covering every criterion, every hook-table flag, and a classic pass. Drive `index.html` in
   headless Chromium over file:// (Playwright). Print the map first, use fresh pickups per section, count events rather
   than exact ticks. Soak endless for about 20,000 ticks with the glitch frozen and invulnerable; check invariants, no
   thrown errors, and render counts above 0 in both 2D and 3D.
6. On a failed check, check the spec and the maze first, then the harness (see pitfalls.md). `reset()` starts in
   `ready`, so pass `phase: 'playing'`. Set camera mode before `reset`.
7. Shell commands: compound commands, shell loops, `$VARIABLES`, heredocs and pipes after `node` were rejected or
   errored. Write scripts with Write, run each as one simple command, and use Edit to patch them.
8. Final report: changed files and what your own checks verified; the verifier decides.
