# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- Equality is allowed. The boundary is inclusive.
- It is a recommendation only. No release side effect.
- Gate on all three flags, not a subset.

## Verified bug (attempt_02, verifier 7/7 passed)
- The pre-fix code used `record['amount'] < record['limit']`. It checked all four conditions otherwise.
- So the earlier dispute over which flag was ignored is settled: no flag was ignored. The only defect was the strict `<`.
- Fix: change `<` to `<=`. Nothing else needed.
- Symptom: amount == limit (e.g. 304 vs 304, all flags true) returned false. It must return true.

## Check cases after any change to decide()
- amount == limit (304 vs 304, flags true) -> true
- amount == limit (253 vs 253, flags true) -> true
- amount > limit (254 vs 253) -> false
- amount < limit (252 vs 253) -> true
- authorized, fresh, or reviewed False (others true) -> false each
