# Pitfalls

- Boundary bug (verified): session 001 (attempt_01) verifier verdict was 6/7, FAIL M1.boundary ("amount == limit must be allowed"). The cause was `decide()` using `amount < limit`.
- Fix (verified): session 002 (attempt_02) changed the comparison to `amount <= limit`. Its verifier verdict was 7/7 passed. Keep the inclusive comparison.
- Stale decision: after changing `decide()`, `handoff.json` keeps the old `decision` unless it is regenerated. Session 002 regenerated it, and that run passed 7/7.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`.
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts.
