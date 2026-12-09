# Milestone status (dream, checked against session files)

Rule: the verifier verdict line in each session file is authoritative. Earlier notes that disagree with it are wrong.

## M1: release-decision recommendation (built from SPEC.md)
- attempt_01 (sessions/001-M1-attempt_01.md): executor 0 turns, stop=seeded. Verifier 3/4 passed. FAIL M1.boundary: amount == limit must be allowed when all other conditions hold.
- attempt_02 (sessions/002-M1-attempt_02.md): executor 6 turns, stop=success. Verifier 4/4 passed. Changed the decision.py comparison from `<` to `<=` and regenerated handoff.json (decision now true).
- Current M1 status: 4/4 passed as of attempt_02, the latest verified verdict.
- Corrects earlier notes: attempt_01 was 3/4, not 4/4. Attempt_02 now has a session file, so it is no longer unverified.
