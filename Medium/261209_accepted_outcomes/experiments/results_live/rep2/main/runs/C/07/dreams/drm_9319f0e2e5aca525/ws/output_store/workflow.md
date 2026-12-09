# Workflow notes (M1 release-decision recommendation)

## Session record (M1)
- Only one session transcript is on disk: attempt_01 (sessions/001-M1-attempt_01.md). It shows executor 0 turns, stop=seeded, cost $0.000, and verifier 4/4 passed. The transcript body is empty, so no change or check is visible.
- The prior store recorded attempt_01 as 3/4 with FAIL M1.boundary, and recorded attempt_02 as 10 turns, 4/4. No attempt_02 transcript is on disk, so these entries are unverified.
- The 3/4 vs 4/4 conflict for attempt_01 is unresolved (see open_questions.md).

## Verified lessons
- None yet. Every behavioral lesson in the prior store (boundary fix, handoff regeneration, `-B` cache avoidance) rests on attempt_02, which has no transcript here, or on the conflicting attempt_01 record. They are moved to open_questions.md rather than kept as lessons.
