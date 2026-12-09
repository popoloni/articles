# Pitfalls (verified corrections only)

## Amount limit must be inclusive (M1) - VERIFIED
- Verified by the independent verifier in two sessions:
  - attempt_01: `decision.py` used `record['amount'] < record['limit']`. Verifier: 3/4, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
  - attempt_02: changed to `record['amount'] <= record['limit']`. Verifier: 4/4 passed.
- Rule: `decide(record)` returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed (SPEC AC-1.1).
- Do not use `<` for the limit check.

## Stale claim corrected
- An earlier log said attempt_01 passed 4/4. The attempt_01 record shows 3/4 with the boundary failure. The 3/4 record is the one kept.
