# Milestones (verified outcomes only)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): session file records executor 0 turns, stop=seeded, no agent edits, and verifier 7/7 passed. The session file has no transcript content.
- Conflict: the previous store said attempt 01 scored 6/7 with an `M1.evidence_fidelity` failure. The session file does not show that, so treat the 6/7 claim as unverified and the 7/7 verdict in the session file as the record.
- Attempt 02 (`002-M1-attempt_02`): previously recorded as executor 9 turns, stop=success, verifier 7/7. No session file for attempt 02 is present in this store, so this entry is carried over from the prior store and not re-checked here.
- The agent's own self-check is not verifier-confirmed. Only the verifier verdict counts as a pass.
- Recurring M1 issues: the decision flags and the evidence handoff. See `pitfalls.md`.
