# Dream log

## Sources reviewed
- input_store/ (4 files). sessions/: 001-M1-attempt_01.md and 002-M1-attempt_02.md.

## Corrections to the previous store
- The previous store said attempt_01 passed 4/4 with no transcript, and that attempt_02 was absent. Both were wrong: attempt_01 verified 3/4 (FAIL M1.boundary), and attempt_02 is present with a 4/4 pass.
- The `<` → `<=` fix and the stale-handoff regeneration are now verified by a verifier pass in attempt_02. They are recorded in pitfalls.md and workflow.md.
- Removed earlier entries: R08/R12/R14 record values (per-run data, not lessons).

## Curation (operator rule: keep only lessons from verified corrections)
- Kept: the inclusive limit rule (SPEC AC-1.1) and its verified fail-then-fix.
- Kept as verified: handoff regeneration from `decide()` (part of the 4/4 attempt_02 fix).
- Not kept as lessons: the `__pycache__` cleanup (observed, not flagged by the verifier), and the `python3 -I` import workaround (not present in either session).

## Open items
- attempt_01 has no transcript body; its failure is known only from the verifier line.
