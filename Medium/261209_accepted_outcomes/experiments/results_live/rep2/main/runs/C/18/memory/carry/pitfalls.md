# Pitfalls

- Boundary check (M1.boundary, unverified against SPEC.md): a strict `<` between `amount` and `limit` would reject the equal case. The quoted AC-1.1 says equality should pass, so check that case first. This is a candidate, not a verified correction.
- attempt_01 verdict is in conflict and unresolved:
  - An older note records verifier 3/4 (FAIL M1.boundary).
  - The session file records "Verifier after this attempt: 4/4 passed."
  - Neither is confirmed. The session has no transcript.
- attempt_01 ran 0 turns (stop=seeded, cost $0.000). It made no edit, so it provides no evidence either way on the boundary.
- attempt_02 `<=` fix with verifier 4/4: memory note only, no session file. Not verified.
