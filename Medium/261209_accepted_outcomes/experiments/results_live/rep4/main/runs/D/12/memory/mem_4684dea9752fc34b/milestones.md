# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent edits. Verifier after this attempt: 6/7 passed. The one FAIL was `M1.boundary`: amount == limit must be allowed when all other conditions hold. This is the verified state of the unmodified seed.
- Attempt 02 (`002-M1-attempt_02`): executor 9 turns, 12 s, stop=success, cost $0.004. Verifier after this attempt: 7/7 passed. It fixed `decide` and regenerated `handoff.json` (see `pitfalls.md`).
- Superseded claims, do not use: attempt 01 "7/7 passed"; attempt 02 "11 turns, 14 s"; "10 turns, 11 s, $0.003"; "7 turns, 13 s"; "6/7 with FAIL `M1.evidence_fidelity`"; "5/7 with `M1.evidence_fields` failing". The session files do not support them.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
