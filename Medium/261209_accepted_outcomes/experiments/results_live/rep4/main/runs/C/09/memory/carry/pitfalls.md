# Pitfalls

## Limit comparison must be inclusive (M1, verified)
- SPEC AC-1.1: `decide(record)` returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified correction: attempt_01 used `amount < limit`. Verifier result 3/4, with FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
- Attempt_02 changed the check to `<=` and passed 4/4 (session transcript confirms the edit).
- Rule: never use `<` for the limit check.

## Superseded entries
- The earlier store said attempt_01 passed 4/4. That was wrong. `001-M1-attempt_01.md` records 3/4 with FAIL M1.boundary. The earlier "3/4 not re-verified" caveat is resolved.
