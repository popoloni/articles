# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded). Verifier verdict 6/7, FAIL M1.boundary.
- sessions/002-M1-attempt_02.md: executor 12 turns, stop=success. Verifier verdict 7/7 passed.

## Corrections applied
- Session 001 verdict: the session file says 6/7 with FAIL M1.boundary. The prior store's 7/7 claim is contradicted and was corrected.
- The prior store said no session 002 existed. It does, and it is now used.
- Equality boundary: the strict `<` bug (FAIL M1.boundary in attempt_01) was fixed to `<=` in attempt_02, and the verifier then passed 7/7. This is recorded as a verified correction.
- Not carried forward: session 002 source values (R12, 304/304, version 2) are specific to that attempt and are not reusable facts.

## Open gaps
- Session 001 has no transcript; its result rests on the verifier verdict alone.
- Session 002's SPEC.md excerpt was truncated; AC-1.3 (no release side effect) was not confirmed in the sessions and is no longer asserted.
