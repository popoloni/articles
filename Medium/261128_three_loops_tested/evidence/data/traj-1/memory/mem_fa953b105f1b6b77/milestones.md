# Milestone status (as recorded by verifier results)

- M13 (endless generation, movement, scoring, AC-13.x): passed 123/123 on attempt 2. Attempt 1 failed on a missing `debug.clearDrones` hook.
- M14 (the glitch, AC-14.x): passed 129/129 on attempt 1. Glitch code was added to `sim.js` (see codebase.md and spec_notes.md).
- Next milestones (M15–M20) follow the same spec and file layout. Expect the same checks: debug hooks exposed on `sim.debug`, seeded randomness, no network, and classic regressions.
