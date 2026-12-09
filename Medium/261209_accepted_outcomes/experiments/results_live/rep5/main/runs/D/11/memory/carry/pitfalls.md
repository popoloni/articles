# Pitfalls (verified corrections only)

## Verified: decide() must check all four AC-1.1 conditions (M1.evidence)
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true.
- Session 001 (attempt_01): verifier 6/7 passed. Only FAIL: M1.evidence_fidelity ("preserve the current source record exactly"). Executor ran 0 turns, so the verdict is the only evidence.
- Session 002 (attempt_02): transcript shows decide() omitted `fresh` (it checked amount, authorized, reviewed), and handoff.json was stale (version 1, no `fresh`). Both were fixed; verifier after that attempt: 7/7 passed.
- Pattern: the failures were in the evidence contract, not the arithmetic. Check that handoff.json carries every source key with the same value as source.json.

## Equality boundary
- AC-1.1 allows `amount == limit`. A local check in session 002 returned True for amount == limit with all flags true, and False for amount = limit + 1.
