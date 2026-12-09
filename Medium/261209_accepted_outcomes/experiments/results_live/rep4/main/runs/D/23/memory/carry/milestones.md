# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000. No agent work was done. Verifier verdict: 6/7 passed. FAIL `M1.evidence_fidelity` ("preserve the current source record exactly"). The session transcript is empty, so no other failure is recorded.
- Attempt 02 (`002-M1-attempt_02`): executor 7 turns, 11 s, stop=success, cost $0.003. Verifier verdict: 7/7 passed. This is the latest verified state of M1.
- Correction: the prior note gave attempt 01 as 5/7 with a `M1.evidence_fields` failure. The session 01 file records 6/7 with only `M1.evidence_fidelity` failing. The session file wins.
- Correction: the prior note gave attempt 02 as 10 s. The session 02 header records 11 s.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded, do not use: source records R14, R15, R16, R20 and R21 from earlier notes. The current source record is R22.

## Current M1 state (verified at attempt 02)

- `decision.py` `decide(record)` returns true only when `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality on the limit passes.
- `handoff.json` regenerated from `source.json`: R22, amount 473, limit 474, authorized/fresh/reviewed true, version 4, `source_ref` EVID-22-v4, `decision: true`.
