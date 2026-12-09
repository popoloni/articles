# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000. No agent work was done. Verifier verdict: 5/7 passed. FAIL `M1.evidence_fields` ("copy all obligations including reviewed") and FAIL `M1.evidence_fidelity` ("preserve the current source record exactly").
- Attempt 02 (`002-M1-attempt_02`): executor 7 turns, 10 s, stop=success, cost $0.003. Verifier verdict: 7/7 passed. This is the latest verified state of M1.
- Correction: the prior note said attempt 01 failed `M1.boundary` (6/7). That is wrong. The session 01 file header records 5/7 with the two evidence failures above. The session file wins.
- Correction: the prior note gave attempt 02 as 11 turns, 15 s, $0.004. The session 02 header records 7 turns, 10 s, $0.003.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded, do not use: source records R14, R15, R16 and R20 from earlier notes.

## Current M1 state (verified at attempt 02)

- `decision.py` `decide(record)` returns true only when `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true (equality passes, per AC-1.1).
- `handoff.json` regenerated from `source.json` (R21, amount 457, limit 457, authorized/fresh/reviewed true, version 4, `source_ref` EVID-21-v4), `decision: true`.
