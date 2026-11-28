# Workflow that worked for milestone work

1. Read SPEC.md sections for the current milestone, then inspect the current workspace state first.
   The workspace persists between attempts. In M13 attempt 02 most of the milestone was already present from
   attempt 01, so the run took 23 turns and $0.12, against 48 turns and $0.28 for attempt 01.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap
   (a missing name, a crash, a wrong value). Fix only those gaps first.
3. Make small, targeted edits with the Edit tool. Keep classic behaviour unchanged.
4. Self-check: write a test script that exercises each criterion and runs a classic regression pass.
   Run the render path too. Use soak runs for invariants over many ticks.
5. Keep scratch scripts out of the deliverable directories. Writing them with the Write tool worked more
   reliably than long shell heredocs, which were rejected for quoting or compound-command reasons.
6. Final report: list the changed files and say what was verified by your own checks. State that the verifier
   decides acceptance.
