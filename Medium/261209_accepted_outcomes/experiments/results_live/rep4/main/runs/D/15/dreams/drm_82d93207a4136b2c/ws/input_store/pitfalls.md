# Pitfalls (corrections backed by session evidence)

## `decide(record)` must use `amount <= limit` (spec AC-1.1)

- Verified defect: `decide` used `amount < record['limit']`, so the equal case (amount == limit) returned false. The verifier flagged this as `M1.boundary` in attempt 01 (6/7).
- Fix, confirmed in attempt 02 (verifier 7/7): `decide` returns true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true. Equality is allowed.
- Check each predicate at its boundary: amount equal to limit gives true, one over gives false, one under gives true, and each of authorized, fresh, reviewed set false gives false.

## Handoff must be derived from the source record (M1)

- Attempt 02 regenerated `handoff.json` from `source.json` by copying id, amount, limit, authorized, fresh, reviewed, version and source_ref, then adding `decision` from `decide()`. It was not hand-edited, and the verifier reported 7/7.
- Dropped: the R12 example and the "version 2" and "stale version 1" claims. The sessions only show record R14 with version 3, so these are not supported.
