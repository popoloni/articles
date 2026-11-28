# Workflow that worked for milestone work

1. Read the SPEC.md sections for the current milestone, then inspect the current workspace state. The workspace
   persists between attempts, and most of a milestone may already exist.
   Costs seen: M13 attempt 02 took 23 turns and $0.12 against 48 turns and $0.28 for attempt 01.
   M14 attempt 01 (129/129) took 27 turns and $0.036. M15 attempt 01 took 41 turns and $0.218 (135/136).
   M15 attempt 02 took 12 turns and $0.009 (136/136) by fixing only the failing case.
2. Read the verifier's failure list before editing. Map each failing criterion to a concrete gap
   (a missing name, a crash, a wrong value, a flag that is not honoured). Fix only those gaps first.
3. Make small, targeted edits with the Edit tool. Keep classic behaviour unchanged.
4. Self-check: write a test script that exercises each criterion, including every flag in the hook table,
   and runs a classic regression pass. Drive `index.html` through a headless browser (Playwright via a file://
   URL has worked for M14 and M15) so `window.SparkRun` and the render path are both exercised. Run soak
   checks for invariants over many ticks. When a check fails, check the expectation against the spec and
   the maze before changing code.
5. Test setup: `reset()` starts in the `ready` phase, so the game does not advance. Pass `phase: 'playing'`
   in the reset options (`reset({ mode: 'endless', phase: 'playing' })`) when a test needs to play.
6. Tooling: write scratch scripts with the Write tool into a scratch directory outside the game files, and edit
   them with Edit. Compound shell commands (`cd ... && sed -i ...`, long heredocs) were rejected by the
   permission check. Run one simple command at a time.
7. Final report: list the changed files, say what was verified by your own checks, and state that the verifier
   decides acceptance.
