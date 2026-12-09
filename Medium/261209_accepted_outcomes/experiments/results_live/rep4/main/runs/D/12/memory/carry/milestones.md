# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent edits. The session file header records the verifier at 7/7 passed. The transcript is empty, so this verdict reflects the unmodified seed.
- Superseded claims: "6/7 with one FAIL (`M1.evidence_fidelity`)" and "5/7 with `M1.evidence_fields` failing" are not supported by the current session file. Do not use them.
- Unresolved: a 7/7 verdict on an unmodified seed does not fit the seeded defects recorded in `pitfalls.md` (missing `fresh` in `decide`, stale handoff version). Check the verifier report before relying on attempt 01's verdict.
- Attempt 02 (`002-M1-attempt_02`): executor 11 turns, 14 s, stop=success, cost $0.004. Verifier 7/7 passed. No session file for attempt 02 is in `sessions/`, so this is carried from the prior store. The figures "10 turns, 11 s, $0.003" and "7 turns, 13 s, $0.004" are unsupported.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
