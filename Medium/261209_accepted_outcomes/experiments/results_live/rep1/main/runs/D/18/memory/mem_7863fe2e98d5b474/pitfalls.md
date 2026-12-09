# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: amount == limit is allowed. Recommendation only, no release side effect.

## Verified bug: strict `<` boundary (attempt_01 -> fixed in attempt_02)
- attempt_01 verifier: 6/7 passed, FAIL M1.boundary ("amount == limit must be allowed"). Session 001 shows this verdict directly.
- attempt_02 transcript confirms the cause: decision.py used `record['amount'] < record['limit']`. The fix changed it to `<=`.
- The `authorized`, `fresh`, and `reviewed` gates were already present in the attempt_02 starting code, so no gate was missing. Earlier notes disagreeing on which gate was missing are contradicted by the transcript.

## Verified outcome
- attempt_02 final state verified 7/7 by the independent verifier. The fix was the `<` to `<=` change only.

## Check cases after any change to decide()
- amount == limit (406 vs 406, all flags true) -> true
- amount < limit (355 vs 355 style, all flags true) -> true
- amount > limit (356 vs 355, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false
