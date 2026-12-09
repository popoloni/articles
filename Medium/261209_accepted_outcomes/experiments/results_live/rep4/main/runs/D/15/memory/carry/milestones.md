# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent edits. Verifier verdict: 6/7 passed, with one FAIL, `M1.boundary` (amount == limit must be allowed when all other conditions hold). This is the seeded state, not agent work.
  - The earlier "7/7" conflict is resolved: the session file itself says 6/7. The "7/7" reading was an error.
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, 13 s, stop=success, cost $0.004. Verifier verdict: 7/7 passed. The agent changed `<` to `<=` in `decide` and regenerated `handoff.json` from `source.json` (see `pitfalls.md`). The session transcript confirms this.
- Source record in attempt 02: id R14, amount 336, limit 338, version 3, source_ref EVID-14-v3, all predicates true.
- Unsupported, do not use: attempt 02 "11 turns, 14 s"; "7 turns, 13 s"; "10 turns, 11 s, $0.003"; attempt 01 "7/7 passed"; "6/7 with FAIL `M1.evidence_fidelity`"; "5/7 with `M1.evidence_fields` failing".
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
