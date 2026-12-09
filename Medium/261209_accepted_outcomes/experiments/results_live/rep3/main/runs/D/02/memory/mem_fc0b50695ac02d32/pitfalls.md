# Pitfalls (verified)

## Boundary comparison in decide() (M1.boundary)
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Attempt_01 used `amount < limit`, so `amount == limit` was wrongly rejected. The verifier failed M1.boundary (6/7).
- Attempt_02 changed the check to `amount <= limit`. Verifier result: 7/7 passed. This fix is verified.
- Check the boundary explicitly: `amount == limit` with other flags true must return True; `amount` one over the limit must return False.
