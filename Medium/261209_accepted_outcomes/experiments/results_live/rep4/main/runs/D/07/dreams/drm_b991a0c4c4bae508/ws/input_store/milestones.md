# Milestones (verified outcomes only)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, stop=seeded, no agent edits. Verifier: 6/7 passed. Failing check: `M1.boundary` (amount == limit must be allowed when all other conditions hold). This corrects the earlier 7/7 record, which the session file contradicts.
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, stop=success, cost $0.004. Verifier: 7/7 passed. Session file confirms this; the earlier "9 turns" figure is corrected to 10.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Recurring M1 issues: the strict-vs-inclusive amount comparison, and a stale evidence handoff. See `pitfalls.md`.
