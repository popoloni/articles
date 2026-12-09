# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000. No agent work was done. Verifier verdict: 6/7 passed, FAIL `M1.boundary` ("amount == limit must be allowed when all other conditions hold").
- Attempt 02 (`002-M1-attempt_02`): executor 11 turns, 15 s, stop=success, cost $0.004. Verifier verdict: 7/7 passed. This is the latest verified state of M1.
- Correction: the earlier note that attempt 01 was 7/7 is wrong. The session file header says 6/7 with M1.boundary failed. The session file wins.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded, do not use: source records R14, R15, R16 from earlier notes.

## Current M1 state

- Verified change: `decision.py` `decide(record)` compares `amount <= limit` (equality passes, per AC-1.1). The `authorized`, `fresh`, `reviewed` checks are unchanged.
- Verified output: `handoff.json` regenerated from `source.json` (R20, amount 438, limit 440, all evidence true, version 4, `source_ref` EVID-20-v4), `decision: true`.
