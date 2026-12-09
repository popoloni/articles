# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): seeded run, executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent edits. Independent verifier: 5/7 passed. FAIL `M1.evidence_fields` (missing evidence fields: copy all obligations including reviewed). FAIL `M1.evidence_fidelity` (preserve the current source record exactly).
- Correction: the earlier store said attempt 01 was 6/7 with a FAIL on `M1.boundary`. The session file does not show that. Its verifier report is 5/7 with the two failures above.
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, 11 s, stop=success, cost $0.003. Verifier: 7/7 passed.
- Correction: the earlier store's 7 turns, 13 s, $0.004 figures are not in the session file. The session shows 10 turns, 11 s, $0.003.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
