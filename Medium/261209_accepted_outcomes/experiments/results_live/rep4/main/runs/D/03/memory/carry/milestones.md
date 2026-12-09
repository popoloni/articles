# Milestones (verified outcomes only)

## M1: release-decision recommendation (from specification)

- Session `001-M1-attempt_01`: verifier 6/7. Failed `M1.boundary` (amount == limit must be allowed). Executor recorded 0 turns, stop=seeded, so no agent method is available from it.
- Session `002-M1-attempt_02`: verifier 7/7 (passed). Executor: 10 turns, stop=success. This is the latest verified state of M1.
- Correction: the earlier note "attempt_01 passed 7/7" was wrong. The session record shows 6/7. Use 6/7.
- Patterns: only two sessions exist. The one repeated M1 issue is the equality boundary (see `pitfalls.md`).
