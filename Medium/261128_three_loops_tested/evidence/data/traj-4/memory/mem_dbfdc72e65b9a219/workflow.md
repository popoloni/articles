# Workflow that worked for milestone work

Costs (turns, USD, verifier): M13 a01 48, $0.28 (120/123); M13 a02 23, $0.12; M14 a01 27, $0.036 (129/129);
M15 a01 41, $0.218 (135/136); M15 a02 12, $0.009 (136/136); M16 a01 23, $0.139 (141/142); M16 a02 7, $0.007 (142/142);
M17 a01 23, $0.030 (147/147).

1. Read the SPEC.md sections for the milestone, then the workspace. The workspace persists, so most of a milestone may
   already exist (M17: most was in sim.js). Map each AC to existing code and look for gaps; don't rewrite.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap (missing name, crash,
   wrong value, unhonoured flag, effect never fired). Fix only those first. Targeted fixes passed in M15 a02, M16 a02, M17 a01.
3. Before the self-check, grep the spec for every `debug.` / `SparkRun.` name and for each announcement or HUD effect,
   and confirm each exists and fires.
4. Small, targeted Edits. Keep classic unchanged. Run `node --check` on each changed JS file.
5. Self-check: one script covering every criterion, every flag in the hook table, and a classic pass. Drive `index.html`
   through headless Chromium over file:// (Playwright, M14 to M17). Print the map before choosing test tiles, use fresh
   pickups per section, and soak-test invariants over many ticks.
6. On a failed check, check the spec and the maze first, then the harness setup (see pitfalls.md). `reset()` starts in
   `ready`, so pass `phase: 'playing'` to play. Set camera mode before `reset`.
7. Keep scratch scripts out of the game files. Compound shell commands, heredocs and pipes after `node` were rejected
   by the permission check. Write the script with Write, then run it as one simple command. If a write is denied, use
   the session scratchpad the environment provides.
8. Final report: list changed files, what your own checks verified, and that the verifier decides acceptance.
