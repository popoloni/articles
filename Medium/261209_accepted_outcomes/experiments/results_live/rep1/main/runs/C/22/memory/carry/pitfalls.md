# Pitfalls

## Boundary comparison (M1.boundary)
- The spec (AC-1.1, as quoted in the store) allows equality: `amount <= limit`.
- A seeded `decide()` may use `amount < limit`. The prior store says the verifier failed this on the boundary, but that 3/4 result conflicts with session 001's header (4/4) and is not confirmed here. Read the seeded comparison yourself and test it against the spec rather than assuming it is right or wrong.
- Checks that should hold per the spec: 440 vs 440 returns true, 441 vs 440 returns false, and any false flag returns false.

## Handoff regeneration
- Regenerate `handoff.json` through `decide()` (AC-1.2). Copy source fields unchanged and set only `decision`.
- The prior store says the harness flagged the `handoff.json` change after writing (session 002, unverified here). Re-parse the file and confirm its fields match `source.json` and `decision` equals `decide(source)`.
- Not verified: that a stale handoff from an earlier attempt held a wrong decision.
