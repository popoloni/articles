# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000. No agent work; the result reflects the seeded state. Verifier verdict: 6/7 passed. Only FAIL: `M1.evidence_fidelity` (stale or missing evidence; preserve the current source record exactly). The session file records no other FAIL.
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, 16 s, stop=success, cost $0.004. Verifier verdict: 7/7 passed.
  - Changed `decision.py` so `decide()` requires `fresh` as well as `authorized` and `reviewed`.
  - Regenerated `handoff.json` from `source.json` (it was at version 2 against the source's 3).
  - Source record in attempt 02: id R16, amount 371, limit 372, version 3, source_ref EVID-16-v3, decision true.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded values, do not use: source record R15 (355/355, EVID-15-v3) and R14 (336/338, EVID-14-v3); attempt 02 timings "10 turns, 15 s", "10 turns, 13 s" and "11 turns, 14 s"; attempt 01 "5/7" and "6/7 with FAIL M1.boundary" (neither is in the session file).
