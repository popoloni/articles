# Milestone status (dream, checked against session files)

## M1: release-decision recommendation (built from SPEC.md)
- Attempt 01 (sessions/001-M1-attempt_01.md): executor 0 turns, stop=seeded, no transcript. Verifier verdict 3/4 passed; FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
- Attempt 02 (sessions/002-M1-attempt_02.md): executor 10 turns, stop=success. Changed `amount < limit` to `amount <= limit` in decision.py and regenerated handoff.json from source.json. Verifier verdict 4/4 passed.
- Status: M1 passing after attempt 02 (verified verdict 4/4).
- Correction to the earlier store: the 001 session file does show 3/4 with the M1.boundary failure. The earlier "4/4 header" claim for 001 was wrong and is withdrawn.
