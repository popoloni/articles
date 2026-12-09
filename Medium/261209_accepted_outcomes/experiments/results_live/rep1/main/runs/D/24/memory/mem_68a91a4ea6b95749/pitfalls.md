# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- Equality is allowed (inclusive boundary). Recommendation only, no release side effect (AC-1.3).

## Verified correction: strict `<` rejects amount == limit
- sessions/001 (attempt_01) verifier: 6/7, FAIL M1.boundary ("amount == limit must be allowed"). Cause: `amount < limit`.
- sessions/002 (attempt_02) changed `<` to `<=`; session header records verifier 7/7 passed.
- Caveat: the sessions/002 transcript's final message says the verifier had not run yet. The header verdict is the verifier's record; treat the 7/7 as the reported outcome and re-check if in doubt.
- The `fresh` gate was already present in the original decide() (sessions/002 transcript). Earlier notes saying `fresh` was missing are contradicted and dropped.

## Boundary check cases (run after any change to decide())
- amount == limit (all flags true) -> true
- amount > limit (all flags true) -> false
- each of authorized, fresh, reviewed false (others true) -> false

## Unresolved
- The attempt_01 failure list in earlier notes (`reviewed` omitted, evidence failures, 5/7) is not supported by sessions/001, which records only FAIL M1.boundary. Use sessions/001 as the source.
</content>
