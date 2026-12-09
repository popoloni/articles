# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded, no transcript). Verifier 7/7 passed.
- No session 002 file is present in sessions/.

## Corrections applied
- The prior store said session 001 failed 6/7 (FAIL M1.boundary). The session file says 7/7 passed. The failure claim is not supported and was removed as a verified fact.
- The prior store's session 002 claims (strict `<` fixed to `<=`, 7/7 after fix, R06 202/202 handoff fix, decide() and handoff.json details) cite a file that is not in sessions/. They were demoted to an unverified candidate in pitfalls.md.
- Operator steering says to curate only verified corrections. Under that rule, the store now holds no verified correction.

## Open gaps
- Session 001 has no transcript, so no defect or fix can be confirmed from it.
- Session 002 is cited but absent. Re-run this dream once it is available to confirm or drop the boundary candidate.
