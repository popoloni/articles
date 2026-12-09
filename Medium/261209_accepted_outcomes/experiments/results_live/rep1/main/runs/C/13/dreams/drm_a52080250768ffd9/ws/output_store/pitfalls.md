# Pitfalls

## Reported, not confirmed by a present transcript
- Boundary comparison (M1.boundary): the store reports `decide()` in `decision.py` used `record['amount'] < record['limit']`. AC-1.1 requires `<=`, so equal amount and limit must return true. The store says this was fixed and verified in attempt_02, but that transcript is not in sessions/. Re-check before relying on it.
- Stale handoff: the store reports `handoff.json` carried `"decision": false` from the `<` bug. Regenerate the decision after any fix; do not trust the old value.

## Not established
- A session with 0 turns provides no evidence about the code, whatever its verifier header says.
- A verifier header that conflicts with the transcript or with other notes is not a verified result.
