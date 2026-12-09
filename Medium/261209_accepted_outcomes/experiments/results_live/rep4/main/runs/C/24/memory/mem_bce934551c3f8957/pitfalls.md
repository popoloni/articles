# Pitfalls

## Limit check is inclusive (verified correction, M1.boundary)
- Session 001 (attempt_01): verifier 3/4. FAIL M1.boundary: "amount == limit must be allowed when all other conditions hold".
- Cause: `decision.py` used strict `amount < limit`, so a record with amount == limit (508 == 508) returned `false`.
- Session 002 (attempt_02): changed the check to `amount <= limit`, keeping `authorized`, `fresh`, `reviewed` required. Verifier 4/4 passed.
- Lesson: use `<=` for the amount-vs-limit comparison. Strict `<` fails M1.boundary.

## handoff.json must match the fixed decision (verified in attempt_02)
- The stale `handoff.json` carried `"decision": false` from the strict comparison.
- attempt_02 regenerated it from `source.json` with the same fields and `decision` set from `decide()`, then checked that all source keys match. Verifier 4/4 passed after this.
- Only one session shows this method, so re-check the values against the workspace files rather than copying them.
