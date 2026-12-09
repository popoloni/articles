# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent work. Verifier verdict: 5/7 passed. FAILs: `M1.evidence_fields` (missing evidence fields; reviewed not copied) and `M1.evidence_fidelity` (evidence not preserved exactly from the current source record).
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, 15 s, stop=success, cost $0.004. Verifier verdict: 7/7 passed.
  - The agent added `reviewed` to `decide()` and added the missing `reviewed` field to `handoff.json`, regenerated from `source.json`.
  - Source record in attempt 02: id R15, amount 355, limit 355, version 3, source_ref EVID-15-v3, all predicates true, decision true.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded values, do not use: source record R14 (336/338, EVID-14-v3); attempt 02 "10 turns, 13 s" and "11 turns, 14 s"; attempt 01 "6/7 with FAIL M1.boundary" (not in the session file).
