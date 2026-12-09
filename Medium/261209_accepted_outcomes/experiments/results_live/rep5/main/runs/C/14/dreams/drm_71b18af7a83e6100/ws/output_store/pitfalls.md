# Pitfalls (verified corrections only)

## Limit comparison must be inclusive (M1): VERIFIED
- Failure (attempt_01, verifier 3/4): `decision.py` used `record['amount'] < record['limit']`, so amount == limit returned False. Verifier: FAIL M1.boundary.
- Fix (attempt_02, verifier 4/4): changed to `record['amount'] <= record['limit']`. Boundary case (amount == limit, other conditions true) returns True.
- Rule from SPEC.md AC-1.1: equality is allowed. `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh` and `reviewed` are all true.
- Check the boundary explicitly (amount == limit) and the negative cases (amount over limit; each of fresh, reviewed, authorized false).

## Keep handoff.json in sync with the decision (M1): VERIFIED in attempt_02
- The handoff's decision field was stale after the fix. attempt_02 regenerated handoff.json from source.json by applying decide() to the source record, so the two cannot drift.
- The handoff holds the source record fields plus "decision". It has no release field (AC-1.3).
