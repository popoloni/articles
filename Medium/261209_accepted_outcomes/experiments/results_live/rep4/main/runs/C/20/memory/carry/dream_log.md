# Dream log

## Sources reviewed
- input_store/ (4 files). sessions/: 001-M1-attempt_01.md only.

## Corrections to the previous store
- The previous dream_log said sessions/ contained 002-M1-attempt_02.md. It does not; only 001 is present. Claims based on attempt_02 are unverified and were removed as lessons.
- The previous store said attempt_01 failed 3/4 (FAIL M1.boundary) and was fixed in attempt_02 to a 4/4 pass. The current session file says attempt_01 had a verifier result of 4/4 passed, with no transcript. This conflicts with the earlier claim, so the boundary fail-then-fix is not kept as a verified correction.
- Stale-handoff regeneration lesson: removed (depends on attempt_02, not present).

## Curation (operator rule: keep only lessons from verified corrections)
- Kept only as a spec requirement, not a verified correction: inclusive limit check (SPEC AC-1.1).
- Removed: R08/R12/R14 per-run record values; `__pycache__` cleanup; `python3 -I` workaround (not in any session).

## Open items
- Resolve attempt_01's verdict (3/4 vs 4/4) from a transcript or verifier record.
- Provide attempt_02's session file, if it exists, to verify the boundary fix and handoff regeneration.
