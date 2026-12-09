# Pitfalls

## Boundary handling (verified)
- attempt_01's `decide()` used `amount < limit`, rejecting amount == limit. The verifier failed it on M1.boundary (6/7).
- attempt_02 changed the check to `amount <= limit`. The verifier passed it (7/7). This is the verified correction.
- Keep `authorized`, `fresh`, and `reviewed` checks in the same expression when editing the amount check.

## Warnings
- A seeded 0-turn run is not a pass (attempt_01).
- The executor's own checks are not the pass signal. attempt_02 said it had not run the verifier; its pass came from the verifier verdict.
