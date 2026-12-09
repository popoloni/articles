# Pitfalls

- Boundary off-by-one (M1.boundary): using `<` between `amount` and `limit` rejects the equal case. AC-1.1 requires equality to pass. Check the equality case first.
  - Verdict conflict: the stored note said attempt_01 was verifier 3/4 (FAIL M1.boundary). The current session file, sessions/001-M1-attempt_01.md, says "Verifier after this attempt: 4/4 passed". The session file is the primary record, so the 3/4 verdict is unconfirmed and the 4/4 verdict is what the session shows. Neither is resolved here.
  - attempt_01 ran 0 turns with no transcript, so no edit was made in it.
  - attempt_02 (memory note only): changing to `<=` was recorded as passing the verifier 4/4. No session file for attempt_02 is present.
