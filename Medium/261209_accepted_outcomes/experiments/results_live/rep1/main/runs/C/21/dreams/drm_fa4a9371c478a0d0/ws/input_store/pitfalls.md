# Pitfalls

## Boundary comparison (M1.boundary) - verified
- The seeded `decide()` used `amount < limit`. The verifier failed it on the boundary (session 001, 3/4).
- Changing the comparison to `amount <= limit` passed the verifier 4/4 (session 002).
- Checks that should hold: equality (440 vs 440) returns true, 441 vs 440 returns false, and a false flag returns false.

## Handoff regeneration - verified in session 002
- Regenerating `handoff.json` through `decide()` (AC-1.2) passed. Copy the source fields unchanged and add only `decision`.
- After writing, the harness flagged the `handoff.json` change. Re-parse the file and confirm its fields match `source.json` and that `decision` equals `decide(source)`.
- Not verified: that a stale handoff in an earlier attempt held a wrong decision. Session 002's record (438 < 440) is not an equality case, so it does not show this.
