# Pitfalls

## Verified correction
- Boundary bug: `decide()` used strict `amount < limit`, but AC-1.1 allows equality. Fix: use `amount <= limit`. The prior store records this as verified by attempt_02 (verifier 7/7).
- Stale derived output: `handoff.json` carried `"decision": false` while the source values were valid. Regenerating it from source.json with the fixed `decide()` gave `decision: true`. Derived files must be regenerated, not hand-edited.

## Warnings
- A seeded 0-turn run is not a pass. Attempt_01 did no work, and its recorded verdict conflicts across notes (see milestones.md). Verify the code yourself.
