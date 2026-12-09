# Pitfalls

## Limit check must be inclusive (M1) — verified correction
- Spec: SPEC AC-1.1. `decide(record)` returns True only when `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality passes.
- Verified: attempt_01 wrote `amount < record['limit']`. Verifier 3/4, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
- Fixed in attempt_02: changed to `<=`. Verifier 4/4 passed.
- Rule: never use `<` for the limit check.

## Stale handoff decision (M1) — verified correction
- attempt_02 found `handoff.json` still held `decision: false` after the limit bug was present, which contradicted the source values.
- Fix that passed the verifier: fix `decide()` first, then regenerate `handoff.json` from `source.json` by calling `decide()` on the source record, rather than hand-copying values.
- Do not leave a decision that was computed from the old function.
