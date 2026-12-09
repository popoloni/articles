# Milestones (verified outcomes only)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, seeded, no agent edits. Verifier 6/7. The session file lists one failing check: `M1.evidence_fidelity` (stale or missing evidence; preserve the current source record exactly). Earlier notes claiming 5/7, a `M1.evidence_fields` failure, or an `M1.boundary` failure are not supported by the session file. Treat them as unverified.
- Attempt 02 (`002-M1-attempt_02`): executor 9 turns, stop=success. Verifier 7/7 passed. This is the latest verified state of M1. (The earlier note of 11 turns does not match the session file.)
- The agent's own self-check in attempt 02 was not verifier-confirmed. Only the verifier verdict counts as a pass.
- Recurring M1 issues across both sessions: the decision flags and the evidence handoff. See `pitfalls.md`.
