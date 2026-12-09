# Pitfalls

## Verified: strict comparison rejects the boundary (M1.boundary)
- Symptom: verifier reports FAIL M1.boundary. attempt_01 scored 3/4 on this.
- Cause: `decide()` used `amount < limit`. AC-1.1 requires `amount <= limit`, so amount == limit must return true.
- Verified fix (attempt_02, verifier 4/4 pass): change the comparison to `<=`.

## Verified: stale handoff carries a wrong decision
- A `handoff.json` from an earlier attempt held `decision: false`, computed by the buggy comparison.
- Fixing `decide()` alone does not fix the handoff. Regenerate it from the source record through `decide()` (AC-1.2). Do not hand-edit the decision.
