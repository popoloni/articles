# Pitfalls

- Boundary off-by-one (M1.boundary): using `<` between `amount` and `limit` rejects the equal case. AC-1.1 requires equality to pass.
  - attempt_01: verifier 3/4 passed, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). That attempt had 0 turns, so the failure was not addressed in it.
  - attempt_02: changing to `<=` fixed it; verifier 4/4 passed.
  - Correction: the earlier note that attempt_01 showed 4/4 is contradicted by the current session file (3/4 FAIL). The 3/4 verdict stands.
- Cross-session pattern: M1.boundary is the one verified failure across both sessions; check the equality case first.
