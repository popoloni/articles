# Milestones (verified against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): seeded run, executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent edits. Verifier verdict: 6/7 passed, with FAIL `M1.boundary` (amount == limit must be allowed). This corrects the 7/7 recorded in the previous store.
- Attempt 02 (`002-M1-attempt_02`): executor 7 turns, 13 s, stop=success, cost $0.004. Verifier verdict: 7/7 passed. This corrects the 10-turn figure in the previous store.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
