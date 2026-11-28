# Workflow that worked for milestone work

1. Read the SPEC.md sections for the current milestone, then the current workspace. The workspace persists between
   attempts, so most of a milestone may already exist.
   Costs: M13 a02 23 turns, $0.12 (a01: 48 turns, $0.28). M14 a01 27 turns, $0.036 (129/129).
   M15 a01 41 turns, $0.218 (135/136). M15 a02 12 turns, $0.009 (136/136). M16 a01 23 turns, $0.139 (141/142).
   M16 a02 7 turns, $0.007 (142/142).
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap (missing name,
   crash, wrong value, unhonoured flag). Fix only those first. Targeted fixes passed the verifier in M15 a02 and M16 a02.
3. Before the self-check, grep the spec for every `debug.` / `SparkRun.` name and confirm each exists exactly.
4. Make small, targeted edits with Edit. Keep classic behaviour unchanged. Run `node --check` on each changed JS file.
5. Self-check: one script covering every criterion, every flag in the hook table, and a classic regression pass.
   Drive `index.html` through headless Chromium over file:// (Playwright has worked for M14 to M16), so
   `window.SparkRun` and the render path both run. Soak-test invariants over many ticks.
6. When a check fails, check the spec and the maze first, then the harness setup (see pitfalls.md).
   Test setup: `reset()` starts in `ready`, so pass `phase: 'playing'` to play. Set camera mode before `reset`.
7. Keep scratch scripts in a scratch directory outside the game files. Run one simple shell command at a time;
   compound commands and long heredocs were rejected by the permission check.
8. Final report: list changed files, what your own checks verified, and that the verifier decides acceptance.
   After a targeted fix, re-run the failing criterion and the classic pass if cheap.
