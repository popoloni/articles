# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent edits. Store records the verifier verdict as 6/7, with one FAIL: `M1.boundary` (amount == limit must be allowed when all other conditions hold). This is the seeded state, not agent work.
  - Conflict: the session file header says "Verifier after this attempt: 7/7 passed", and its transcript is empty. The session file does not confirm 6/7 or 7/7. Treat the verdict as unresolved until the verifier output is checked.
- Attempt 02 (`002-M1-attempt_02`): store records executor 9 turns, 12 s, stop=success, cost $0.004, and verifier 7/7 passed. It fixed `decide` and regenerated `handoff.json` (see `pitfalls.md`). No session file for attempt 02 is in `sessions/`, so this rests on the store alone.
- Unsupported claims, do not use: attempt 01 "7/7 passed" (see conflict above, unresolved); attempt 02 "11 turns, 14 s"; "10 turns, 11 s, $0.003"; "7 turns, 13 s"; "6/7 with FAIL `M1.evidence_fidelity`"; "5/7 with `M1.evidence_fields` failing".
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
