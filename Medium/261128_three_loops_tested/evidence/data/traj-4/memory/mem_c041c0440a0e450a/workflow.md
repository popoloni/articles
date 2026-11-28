# Workflow that worked for milestone work

1. Read SPEC.md sections for the current milestone, then inspect the current workspace state first.
   The workspace persists between attempts. Most of a milestone is often already present from an earlier
   attempt. M13 attempt 02 took 23 turns and $0.12 against 48 turns and $0.28 for attempt 01.
   M14 attempt 01 (all 129 checks passed) took 27 turns and $0.036.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap
   (a missing name, a crash, a wrong value). Fix only those gaps first.
3. Make small, targeted edits with the Edit tool. Keep classic behaviour unchanged.
4. Self-check: write a test script that exercises each criterion and runs a classic regression pass.
   Drive `index.html` through a headless browser (Playwright via a file:// URL worked for M14) so the
   `window.SparkRun` API and render path are both exercised. Use soak runs for invariants over many ticks.
   Check the expectation against the spec before changing code when a check fails.
5. Keep scratch scripts out of the deliverable directories, in the scratchpad. Writing them with the Write tool
   worked reliably. Long shell heredocs and compound commands such as `cd ... && sed -i ...` were rejected
   by the permission check; use the Edit tool on the script instead.
6. Final report: list the changed files and say what was verified by your own checks. State that the verifier
   decides acceptance.
