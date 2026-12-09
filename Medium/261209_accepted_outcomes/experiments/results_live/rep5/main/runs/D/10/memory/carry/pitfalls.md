# Pitfalls (verified corrections only)

## Verified: decide() and handoff must carry `reviewed` (M1.evidence)
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true.
- Session 001 (attempt_01): verifier 5/7 passed. FAIL M1.evidence_fields ("copy all obligations including reviewed") and FAIL M1.evidence_fidelity ("preserve the current source record exactly"). Executor ran 0 turns, so the verdict is the only evidence.
- Session 002 (attempt_02): transcript shows decide() omitted `reviewed` and handoff.json lacked it. Both were fixed; verifier after that attempt: 7/7 passed.
- Pattern: both failures were in the evidence contract, not the arithmetic. Check every source key is in handoff.json and equal to source.json.

## Equality boundary
- AC-1.1 allows `amount == limit`. Session 002 source had amount 253 and limit 253 with all flags true; decide() returned true.
- Local check: amount == limit with all flags true returns True; amount = limit + 1 returns False.
