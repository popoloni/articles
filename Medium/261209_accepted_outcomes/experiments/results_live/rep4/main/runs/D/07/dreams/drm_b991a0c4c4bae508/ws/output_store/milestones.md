# Milestones (verified against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent edits. Verifier after this attempt: 7/7 passed (session header).
- Conflict: the input store recorded attempt 01 as 6/7 with `M1.boundary` failing. The session file says 7/7. The 6/7 claim is not supported by any session here, so it is not kept as a fact. Treat the attempt 01 verdict as unresolved.
- Attempt 02 is cited in the input store (10 turns, 7/7, stop=success) but has no session file in `sessions/`. Those figures are unverified here.
- The attempt 01 pass came from a seeded run with zero executor turns. A verifier pass on a seeded state does not show that the agent did any work.
- Only the independent verifier verdict counts as a pass. An agent's self-check is unconfirmed until the verifier reports.
