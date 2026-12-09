# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`, the only session file on disk): executor 0 turns, 0 s, stop=seeded, cost $0.000. No agent work was done; the state was seeded. The session header records the verifier verdict after this attempt as 7/7 passed.
- Attempt 02 (`002-M1-attempt_02`): no session file on disk. Its turns, timings, fix and verdict are recorded only in older notes and are NOT verified here. Do not treat them as established.
- Conflict: older notes claim attempt 01 was 6/7 with a failed `M1.boundary`. The session header says 7/7. The session file wins, so the 6/7 claim is not curated.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded, do not use: source records R14, R15, R16 from earlier notes.

## Current M1 state

- No verified change to `decide()` is recorded. Re-check the boundary behaviour against the specification rather than relying on earlier notes.
