# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1) — verified
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: amount == limit is allowed. Recommendation only, no release side effect.

## Verified correction: strict `<` fails the boundary
- Verified in sessions/001 (attempt_01): the verifier reported 6/7 with FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
- Verified in sessions/002 (attempt_02): decision.py had `amount < limit`; the agent changed it to `<=`. The verifier then reported 7/7 passed.
- Rule: never use `<` for the amount check. Re-read decide() against AC-1.1 after any edit.

## Boundary check cases (run after any change to decide())
- amount == limit (440 vs 440, all flags true) -> true
- amount > limit (441 vs 440, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false
