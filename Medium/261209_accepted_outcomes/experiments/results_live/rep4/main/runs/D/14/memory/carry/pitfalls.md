# Pitfalls (corrections backed by session evidence)

## `decide(record)` must use `amount <= limit` (spec AC-1.1)

- Verified defect in the seed: `decide` used `amount < record['limit']`, so the equal case (amount == limit) returned false. The verifier flagged this as `M1.boundary` (reported as 6/7 in the store; see the verdict conflict in `milestones.md`).
- Fix (attempt 02, per store): `decide` returns true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true. The store records the verifier at 7/7 afterward. The attempt 02 transcript is not in `sessions/`.
- Check each predicate at its boundary: equal true, one over false, one under true, and each of authorized, fresh, reviewed false gives false.
- Dropped: the claim that `fresh` was missing from the seed. The store marks it as contradicted.

## Handoff must be derived from the source record (M1)

- Verified defect in the seed: `handoff.json` had `decision: false` for R12 (amount 304 == limit 304), a stale result of the `<` bug.
- Fix (attempt 02, per store): regenerate `handoff.json` from `source.json` by copying id, amount, limit, authorized, fresh, reviewed, version and source_ref, and adding `decision` from `decide()`. Do not hand-edit it. The store records 7/7 from the verifier.
- Dropped: the "stale version 1" claim. The seed `version` was 2, matching `source.json`.
