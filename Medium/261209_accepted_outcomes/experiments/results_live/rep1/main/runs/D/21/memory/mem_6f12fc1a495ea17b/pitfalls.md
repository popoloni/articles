# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1) — verified by verifier 7/7 (sessions/002)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are ALL true.
- Equality is allowed (inclusive boundary). Recommendation only, no release side effect.
- Verified failure in sessions/002 before the fix: decide() omitted the `reviewed` gate, so an unreviewed record could return true. Fix: add `and record['reviewed']`.

## Amount check
- Use `<=`, as AC-1.1 says equality is allowed. Note: an earlier entry said attempt_02 changed `<` to `<=`; sessions/002 shows `<=` already present at the start, so that claim is unsupported and was removed.

## Handoff evidence fields (verifier FAILs in sessions/001)
- M1.evidence_fields: handoff omitted `reviewed`. Every source field, including `reviewed`, must be copied.
- M1.evidence_fidelity: handoff was stale or incomplete. Copy the current source record exactly.

## Boundary check cases (run after any change to decide())
- amount == limit (440 vs 440, all flags true) -> true
- amount > limit (441 vs 440, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false

## Unverified
- The sessions/001 verdict (5/7) does not list a boundary failure. Earlier entries claiming a 6/7 boundary failure in attempt_01 are not supported and were dropped.
