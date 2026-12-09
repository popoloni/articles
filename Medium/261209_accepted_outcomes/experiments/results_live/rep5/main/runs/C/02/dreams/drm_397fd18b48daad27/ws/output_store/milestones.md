# Milestone status (updated by dream)

## M1 (release-decision recommendation, built from specification)
- Attempt 01: verifier reported 3/4 passed. FAIL on M1.boundary: amount == limit
  must be allowed when all other conditions hold. The executor ran 0 turns, so no
  work from this attempt is recorded.
- Attempt 02: executor ran 11 turns; verifier reported 4/4 passed. This is the
  current status of M1.
- Correction: the earlier note that attempt 01 passed 4/4 is contradicted by the
  attempt 01 session record (3/4, boundary failure). Use the 3/4 result.
