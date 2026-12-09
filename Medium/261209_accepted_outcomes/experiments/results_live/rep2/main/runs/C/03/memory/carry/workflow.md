# Workflow notes (M1 release-decision recommendation)

## Session log
- M1 / attempt_01: executor ran 0 turns (stop=seeded, cost $0.000). Independent verifier reported 3/4 passed; FAIL on M1.boundary (amount == limit must be allowed when all other conditions hold). No transcript body, so no fix is recorded from this attempt.
- M1 / attempt_02: executor ran 14 turns (stop=success, cost $0.004). Independent verifier reported 4/4 passed after the fix below.

## Verified corrections (curated)
- **Boundary comparison (AC-1.1):** `decide(record)` must return true when `amount <= limit` (equality is allowed) and `authorized`, `fresh`, and `reviewed` are all true. The verifier failed the `<` version (attempt_01) and passed the `<=` version (attempt_02). The fix was a one-token change in `decision.py`.
- **Derived handoff:** Regenerate `handoff.json` by computing `decision` from `decide()` applied to `source.json`, not by hand-editing. The regenerated content matched the prior file except for the corrected decision logic.
- **Cleanup:** Import checks create `__pycache__/`. Remove it before finishing so it is not left in the workspace.

## Workflow notes
- Run one simple Bash command per call. A batched multi-check command returned a parse error in attempt_02, and splitting the checks worked.
- The release-decision output is a recommendation only (AC-1.3). Neither file triggers a release side effect.

## Correction to prior store
- The earlier entry said attempt_01 passed 4/4 and that no verified corrections existed. The session record shows 3/4 with a boundary failure, and attempt_02 records a verified correction. This entry replaces the earlier one.
