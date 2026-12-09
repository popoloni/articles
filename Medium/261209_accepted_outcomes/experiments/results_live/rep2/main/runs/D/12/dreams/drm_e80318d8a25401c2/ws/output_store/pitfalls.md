# Pitfalls

## Verified correction (attempt_02, verifier 7/7)
- `decide()` used `amount < limit`, rejecting amount == limit. Fix: `amount <= limit`. Keep all four conditions (`authorized`, `fresh`, `reviewed`, and the amount check).
- `handoff.json` was stale: `decision` was false although the record satisfies AC-1.1. Fix: regenerate it from `source.json` (see workflow.md); its evidence fields (`version`, `source_ref`) already matched the source.

## Pattern across sessions
- Boundary handling is the recurring defect: attempt_01 failed M1.boundary, and attempt_02 fixed the same `<` vs `<=` bug.
- Derived artifacts can drift from their source: `handoff.json` disagreed with `source.json` and the decision logic. Check both the code and the handoff.

## Warnings
- A seeded 0-turn run (attempt_01) is not a pass. Verify the code and the verifier verdict rather than trusting the seeded state.
- An executor's own checks are not the pass signal; attempt_02's final message stated the verdict was still pending.
