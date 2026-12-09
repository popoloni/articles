# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1, verified)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: equality is allowed.
- Recommendation only. No release side effect.
- Gate on all three flags, not a subset.

## Verified correction: strict boundary bug (attempt_01 -> attempt_02)
- attempt_01 verifier: 6/7 passed, FAIL M1.boundary ("amount == limit must be allowed"). Its session file is the only source for this verdict; the "7/7" header claim in the earlier log is not supported.
- Defect: `decide()` used `record['amount'] < record['limit']`. The flag checks were already correct.
- Fix (attempt_02): change `<` to `<=`. Nothing else changed.
- attempt_02 verifier: 7/7 passed. Transcript confirms the fix and the self-run checks below.

## Check cases after any change to decide()
- amount == limit (304 vs 304, flags true) -> true
- amount == limit (253 vs 253, flags true) -> true
- amount > limit (254 vs 253) -> false
- amount < limit (252 vs 253) -> true
- authorized, fresh, or reviewed False (others true) -> false each
