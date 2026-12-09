# Pitfalls

## Boundary handling (store claim, unverified in current sessions)
- The store reports `decide()` used `amount < limit`, rejecting amount == limit, and that the fix is `amount <= limit`. The supporting transcript (attempt_02) is not in sessions/, so confirm against the spec and the verifier before applying.
- Keep all four AC-1.1 conditions (`authorized`, `fresh`, `reviewed`, amount check) when editing.

## Derived artifacts
- The store reports `handoff.json` can disagree with `source.json` and the decision logic (decision false where the record satisfies AC-1.1). Unverified here. If a handoff exists, check it against the code and the source.

## Warnings
- A seeded 0-turn run is not a pass. attempt_01 shows 0 turns and a 7/7 verdict that conflicts with the store's 6/7; do not treat either as proof of a pass.
- An executor's own checks are not the pass signal. Use the verifier verdict.
