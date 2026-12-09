# Dream log

## Sources reviewed
- input_store/ (4 files). sessions/: 001-M1-attempt_01.md and 002-M1-attempt_02.md.

## Corrections to the previous store
- The previous dream_log said 002 was absent. It is present; attempt_02 is verified (verifier 4/4 passed).
- The previous store said attempt_01 passed 4/4. Session 001 states 3/4, FAIL M1.boundary. The 3/4 FAIL is the verified verdict.
- The previous "boundary fail-then-fix" lesson is now verified: 001 shows the failure, 002 shows the `<=` fix and the 4/4 pass.

## Curation (operator rule: keep only lessons from verified corrections)
- Kept: inclusive limit check (verified by 001 FAIL and 002 PASS).
- Kept with caveat: regenerate `handoff.json` via `decide()` (used in the passing attempt, not isolated by the verdict).
- Removed: per-run record values (R08/R12/R14/R20); `__pycache__` cleanup; `python3 -I` workaround (not in any session).

## Open items
- SPEC AC-1.3 and the rest of SPEC.md are not in the sessions; confirm them from the workspace SPEC.md before relying on them.
