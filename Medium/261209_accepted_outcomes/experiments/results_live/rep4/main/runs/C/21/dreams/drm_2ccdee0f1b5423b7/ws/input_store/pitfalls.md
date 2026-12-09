# Pitfalls

## Limit check must be inclusive (M1) — verified correction
- Verified: attempt_01 verifier 3/4, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). The seeded `decision.py` used `amount < record['limit']`.
- Verified fix: attempt_02 changed the check to `amount <= limit`. Verifier 4/4 passed.
- Rule: `decide(record)` returns `bool(amount <= limit and authorized and fresh and reviewed)`. Test `amount == limit` with all other conditions true.

## Handoff regeneration — used in the passing attempt, not separately verified
- attempt_02 regenerated `handoff.json` by running `decide()` on `source.json` rather than editing the file by hand. The 4/4 verdict covers the whole attempt, so this step is not isolated as a verified correction.
