# Pitfalls (verified corrections only)

## Equality boundary: use `<=`, not `<`
- Verified: attempt_01 verifier verdict was 6/7 with FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
- Cause: `decide()` used strict `amount < limit`.
- Verified fix (attempt_02): change to `amount <= limit`. Verifier verdict became 7/7 passed.

## decide() must check all four AC-1.1 conditions
- AC-1.1 (SPEC.md excerpt read in attempt_02): `decide(record)` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- Keep each check explicit. Do not assume one flag implies another.

## Evidence contract
- attempt_01: executor seeded, 0 turns, no transcript. The verifier verdict (6/7, FAIL M1.boundary) is the only evidence for it.
- attempt_02: 12 turns, verifier 7/7 passed.
- Check that handoff.json carries every source key with the same value as source.json.
