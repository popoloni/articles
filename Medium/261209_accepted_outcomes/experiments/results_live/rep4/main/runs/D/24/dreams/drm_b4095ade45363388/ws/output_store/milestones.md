# Milestones

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, stop=seeded, cost $0.000. No agent work. Verifier: 6/7, failing `M1.boundary` ("amount == limit must be allowed when all other conditions hold").
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, 13 s, stop=success, cost $0.004. Verifier: 7/7 passed (verdict from the session header). The earlier store values (7 turns, $0.003, "transcript not in sessions/") are wrong: the transcript is in `sessions/`.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not a pass.
- Current source record: R24 (`source.json`: amount 508, limit 508, authorized/fresh/reviewed true, version 4, `source_ref` EVID-24-v4). Earlier records R14, R15, R16, R20, R21, R22 are superseded; do not use them.
