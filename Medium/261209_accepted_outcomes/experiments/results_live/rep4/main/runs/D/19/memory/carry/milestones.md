# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000. No agent work; the state was seeded. Verifier after this attempt: 6/7 passed, with one FAIL: `M1.boundary` (amount == limit must be allowed when all other conditions hold). Corrected: the earlier note of 7/7 for this attempt contradicts the session header and is withdrawn.
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, 13 s, stop=success, cost $0.004. Verifier after this attempt: 7/7 passed.
  - Fix: `decide()` changed from `amount < limit` to `amount <= limit`. The `authorized`, `fresh` and `reviewed` checks were already present.
  - Source record used: id R18, amount 406, limit 406, authorized/fresh/reviewed true, version 3, source_ref EVID-18-v3.
  - Pre-fix handoff had `decision: false`; after regeneration it is `true`.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded, do not use: source records R14, R15, R16 from earlier notes; attempt 02 timings 15 s, 16 s and 14 s (the session header says 13 s).

## Current M1 state

- The verified boundary fix (`<=`) is the only change recorded as verified.
</content>
