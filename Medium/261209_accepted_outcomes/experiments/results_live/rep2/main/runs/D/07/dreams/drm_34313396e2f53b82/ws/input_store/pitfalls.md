# Pitfalls

## Verified
- Boundary bug: `decide()` used strict `amount < limit`, but AC-1.1 allows equality. The verifier failed M1.boundary on attempt_01 for this reason. Fix: use `amount <= limit`. Verified by attempt_02 (7/7).
- A stale derived output can follow from the same bug: `handoff.json` carried `"decision": false` while source values were valid. Regenerating it from source.json with the fixed `decide()` gave `decision: true`.
- Do not treat a seeded 0-turn run as a pass. Attempt_01 did no work and failed the verifier; check the code yourself.
