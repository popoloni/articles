# Pitfalls (corrections backed by session evidence)

## `decide(record)` must check all four predicates (spec AC-1.1)

- Verified: the seeded `decision.py` (the starting state of attempt 02) returned `amount <= limit and authorized and reviewed`. It ignored `fresh`.
- Verified fix (attempt 02): `decide` returns true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true. The verifier then reported 7/7.
- Equality is allowed (`amount <= limit`). The seed already used `<=`. Attempt 02's self-check gave: equal true, one over false, one under true, and each of authorized, fresh, reviewed set to false gives false.
- Not supported: the earlier claims about attempt 01's code (that it ignored `reviewed`, or used `<`). The attempt 01 transcript is empty, so these cannot be verified.

## Handoff must be derived from the source record (M1)

- Verified: the seeded `handoff.json` had `version` 1 while `source.json` had `version` 2. It was stale.
- Verified fix (attempt 02): regenerate `handoff.json` from `source.json`, copying id, amount, limit, authorized, fresh, reviewed, version and source_ref, and adding `decision` from `decide()`. Do not hand-edit it. The verifier reported 7/7.
- Not supported: that attempt 01's handoff omitted `reviewed`. The seeded handoff in attempt 02's transcript included it.
