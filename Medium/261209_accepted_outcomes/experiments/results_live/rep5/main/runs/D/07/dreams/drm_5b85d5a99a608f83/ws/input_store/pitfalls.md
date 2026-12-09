# Pitfalls (verified corrections only)

## Boundary comparison in decide() (verified)
- Defect: `decide()` used `record['amount'] < record['limit']`, so amount == limit returned false.
- Evidence: sessions/002-M1-attempt_02.md, verifier 7/7 passed after the fix. Session 001 (sessions/001-M1-attempt_01.md) failed verifier check M1.boundary with the same description ("amount == limit must be allowed"), but has no transcript, so its cause is not confirmed.
- Correction: use `<=` for the amount check. SPEC AC-1.1 (quoted in session 002) says equality is allowed.
- Test the boundary explicitly: amount == limit must give true when the other flags are true.

## Stale handoff output (verified in session 002)
- handoff.json held `"decision": false` for R06 (amount 202 == limit 202) after the faulty comparison. Regenerating it from source.json and decide() gave `"decision": true`.
- Regenerate handoff.json from source.json rather than retyping fields.
