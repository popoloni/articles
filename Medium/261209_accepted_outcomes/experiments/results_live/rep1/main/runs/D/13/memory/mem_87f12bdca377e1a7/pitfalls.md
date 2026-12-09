# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: equality is allowed.
- Recommendation only. No release side effect.
- Gate on all three flags, not a subset.

## Boundary bug (reported fixed in attempt_02)
- Pre-fix code used `record['amount'] < record['limit']` (strict). The other conditions were already checked.
- No flag was ignored. The only defect was the strict `<`. Fix: change `<` to `<=`; nothing else needed.
- Symptom: amount == limit (e.g. 304 vs 304, all flags true) returned false; it must return true.
- Provenance: the store reports verifier 7/7 for attempt_02. Its transcript is not in sessions/, so this is recorded, not re-checked.

## Check cases after any change to decide()
- amount == limit (304 vs 304, flags true) -> true
- amount == limit (253 vs 253, flags true) -> true
- amount > limit (254 vs 253) -> false
- amount < limit (252 vs 253) -> true
- authorized, fresh, or reviewed False (others true) -> false each
