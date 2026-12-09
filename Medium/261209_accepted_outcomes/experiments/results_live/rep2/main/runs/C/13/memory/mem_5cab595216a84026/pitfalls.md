# Pitfalls

- Boundary off-by-one (M1.boundary): using `<` between `amount` and `limit` rejects the equal case. AC-1.1 requires equality to pass. The attempt_02 fix to `<=` passed the verifier 4/4 (carried forward from the prior store).
- Attempt_01 verdict: the session file now records "Verifier after this attempt: 4/4 passed". The earlier 3/4 FAIL on M1.boundary recorded in the prior store is not in the current session file, so that conflict is no longer supported by the sources. The attempt has 0 turns and no transcript, so it is not evidence of a fix or a failure.
