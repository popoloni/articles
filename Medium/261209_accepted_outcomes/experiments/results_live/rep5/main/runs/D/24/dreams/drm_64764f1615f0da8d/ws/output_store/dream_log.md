# Dream log

## Sources reviewed
- input_store/: codebase.md, pitfalls.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: 0 turns (seeded), verifier 6/7, FAIL M1.boundary.
- sessions/002-M1-attempt_02.md: 10 turns, verifier 7/7 passed. Present in this batch (2 sessions).

## Corrections applied
- Restored attempt_01 = 6/7 with M1.boundary failure (the session file records it). The earlier 7/7 / "no failure" claim was wrong.
- Dropped the claims that decide() omitted `fresh` and that handoff.json had a stale version: attempt_02's transcript does not show either.
- Moved attempt_02 facts from "pending" to verified (see codebase.md, pitfalls.md, workflow.md).

## Open gaps
- AC-1.3 (no release side effect) unconfirmed; spec text was truncated.
- Session 001 has no transcript, so only its verifier verdict is verified.
