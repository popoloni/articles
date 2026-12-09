# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): seeded run, executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent edits. The session file header records the verifier at 6/7 passed, with one FAIL listed: `M1.evidence_fidelity` (preserve the current source record exactly).
- Unresolved: the store has conflicting claims about attempt 01's verdict (6/7 with one FAIL, versus 5/7 with `M1.evidence_fields` also failing). The session file supports only 6/7 with the single `M1.evidence_fidelity` line. Treat the 5/7 claim as unverified until the verifier report is checked.
- Attempt 02 (`002-M1-attempt_02`): executor 11 turns, 14 s, stop=success, cost $0.004. Verifier: 7/7 passed.
- The session file does not support the earlier "10 turns, 11 s, $0.003" or "7 turns, 13 s, $0.004" figures. Use 11 turns, 14 s, $0.004.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
