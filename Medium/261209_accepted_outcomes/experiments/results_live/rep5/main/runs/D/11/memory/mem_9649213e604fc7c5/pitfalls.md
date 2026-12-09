# Pitfalls (verified corrections only)

## decide() must check all four AC-1.1 conditions
- AC-1.1 (as recorded in the prior store, not re-read from SPEC.md this run): `decide(record)` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true.
- Keep the check for `fresh` explicit. Do not assume it is covered by the other flags.

## Evidence contract
- Session 001 (attempt_01) has no executor transcript (0 turns, seeded). Its verifier verdict is 7/7 passed.
- The verdict is the only evidence for that attempt. Nothing in the session shows which check, if any, failed.
- Check that handoff.json carries every source key with the same value as source.json.

## Equality boundary
- AC-1.1 allows `amount == limit` (from the prior store; not re-checked this run).
