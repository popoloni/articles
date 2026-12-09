# Milestone status (updated by dream)

## M1: release-decision recommendation (built from SPEC.md)
- Attempt 02: verifier verdict 4/4 passed (session 002: executor 9 turns, stop=success). Its transcript shows the boundary fix applied in `decision.py` (see pitfalls.md).
- Attempt 01: verifier verdict 3/4 passed, with FAIL on M1.boundary (amount == limit must be allowed). Session 001 ran 0 executor turns (stop=seeded) and records no work.
- Correction to the earlier store: the earlier note said session 001 reported 4/4. The session file itself says 3/4. Treat 3/4 as the verified attempt 01 result.
- Status now: M1 is verified as passing after attempt 02. Attempt 01 is verified as failing on the boundary check only.
