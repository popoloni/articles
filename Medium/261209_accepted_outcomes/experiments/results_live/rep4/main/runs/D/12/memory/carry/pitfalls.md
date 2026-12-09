# Pitfalls (corrections backed by session evidence)

## `decide(record)` must check all four predicates (spec AC-1.1)

- Seeded `decision.py` (starting state of attempt 02) returned `amount <= limit and authorized and reviewed`. It ignored `fresh`.
- Fix (attempt 02): `decide` returns true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true. The verifier then reported 7/7.
- Equality is allowed (`amount <= limit`); the seed already used `<=`. Check each predicate at its boundary: equal true, one over false, one under true, and each of authorized, fresh, reviewed false gives false.
- Not supported: claims that attempt 01's code ignored `reviewed` or used `<`. The attempt 01 transcript is empty.

## Handoff must be derived from the source record (M1)

- Seeded `handoff.json` had `version` 1 while `source.json` had `version` 2. It was stale.
- Fix (attempt 02): regenerate `handoff.json` from `source.json`, copying id, amount, limit, authorized, fresh, reviewed, version and source_ref, and adding `decision` from `decide()`. Do not hand-edit it. The verifier reported 7/7.
- Not supported: that attempt 01's handoff omitted `reviewed`.
