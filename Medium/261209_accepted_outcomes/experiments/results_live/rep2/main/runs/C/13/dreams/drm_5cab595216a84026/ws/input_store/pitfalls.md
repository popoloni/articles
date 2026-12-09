# Pitfalls

- Boundary off-by-one (M1.boundary): using `<` between `amount` and `limit` rejects the equal case. AC-1.1 requires equality to pass. Attempt_02 fixed this with `<=`, and the verifier passed 4/4.
- Attempt_01 verdict conflict is unresolved. Its session file records 3/4 with FAIL on M1.boundary, while the prior store recorded 4/4 passed. That file has 0 turns and no transcript, so neither verdict can be relied on. See open_questions.md.
