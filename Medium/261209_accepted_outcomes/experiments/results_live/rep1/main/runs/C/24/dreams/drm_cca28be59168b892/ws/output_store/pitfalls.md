# Pitfalls

## Verified corrections
- Boundary comparison (M1.boundary): `decision.py` used `amount < limit`, which rejected amount == limit. Changing it to `amount <= limit` (as AC-1.1 requires) made the verifier report 4/4 passed (attempt 02).
- Stale handoff: `handoff.json` still held `"decision": false` from the buggy code. It must be regenerated after the fix; the old value was the boundary bug carried into the handoff.
- Do not hand-edit the decision. Regenerate handoff.json by calling `decide()` on the source record (attempt 02 did this and the verifier passed).

## Open
- Attempt 01's transcript is empty, so its 3/4 result cannot be traced to a code change. Only its header is on record.
