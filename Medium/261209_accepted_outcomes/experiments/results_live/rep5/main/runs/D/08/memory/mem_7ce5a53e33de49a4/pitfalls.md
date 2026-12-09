# Pitfalls (verified corrections only)

## Verified: amount boundary must be inclusive (M1.boundary)
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Defect (session 001, attempt_01): verifier verdict 6/7, FAIL M1.boundary, "amount == limit must be allowed when all other conditions hold". Executor had 0 turns, so no transcript shows the code; the verdict is the evidence.
- Fix (session 002, attempt_02): the transcript shows `decide()` used `amount < limit`. It was changed to `amount <= limit`. Verifier verdict after that attempt: 7/7 passed.
- Check: a record with amount == limit (all flags true) must return True; amount = limit + 1 must return False.
