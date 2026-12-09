# Pitfalls

- Boundary off-by-one (M1.boundary): using `<` between `amount` and `limit` rejects the equal case, but AC-1.1 requires equality to pass. Check the equality case first.
- Verdict conflict for attempt_01, unresolved:
  - The older stored note said attempt_01 was verifier 3/4 (FAIL M1.boundary).
  - The session file sessions/001-M1-attempt_01.md says "Verifier after this attempt: 4/4 passed".
  - Neither verdict is confirmed. The session file is the primary record, but it has no transcript.
- attempt_01 ran 0 turns (stop=seeded, cost $0.000), so it made no edit and gives no evidence for or against the boundary fix.
- attempt_02 (memory note only): changing to `<=` was recorded as passing the verifier 4/4. No session file is present, so this is not verified here.
