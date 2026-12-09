# Pitfalls

## Verified
- Boundary comparison (M1.boundary): `decide()` in `decision.py` used `record['amount'] < record['limit']`. The verifier failed it in attempt_01 (3/4). AC-1.1 requires `<=`, so equal amount and limit must return true. The fix was verified in attempt_02 (4/4).
- Stale handoff: `handoff.json` carried `"decision": false`, the output of the `<` bug. Re-deriving the decision after the fix is required, since the old value stays wrong until regenerated.

## Not established
- A session with 0 turns provides no evidence about the code, whatever its header says.
