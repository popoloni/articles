# Pitfalls

## Limit comparison must be inclusive (M1) [verified]
- SPEC AC-1.1: `decide(record)` returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified correction: attempt_01 (`sessions/001-M1-attempt_01.md`) used `amount < limit`. Its verifier result was 3/4 passed, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
- attempt_02 (`sessions/002-M1-attempt_02.md`) changed the line to `<=`. Its verifier result was 4/4 passed.
- Rule: use `<=` for the limit check. Never `<`.

## Stale derived file after a source fix [verified in attempt_02 transcript]
- `handoff.json` still had `decision: false` after the comparison was fixed. Hand-editing it would be the wrong approach. Regenerate it by calling `decide()` on `source.json`.
