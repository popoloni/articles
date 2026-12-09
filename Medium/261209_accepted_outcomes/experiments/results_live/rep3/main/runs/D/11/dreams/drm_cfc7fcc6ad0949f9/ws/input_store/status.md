# Memory status

- Sessions this dream: `sessions/001-M1-attempt_01.md` and `sessions/002-M1-attempt_02.md` (both milestone M1: decision function plus evidence handoff).
- attempt_01: 0 turns, 0 s, stop=seeded, cost $0.000. Verifier verdict (session file): 6/7 passed, FAIL M1.evidence_fidelity. The earlier 5/7 verdict with a FAIL M1.evidence_fields is not in the session file and is dropped.
- attempt_02: 10 turns, 13 s, stop=success, cost $0.004. Verifier verdict: 7/7 passed. It added the missing `fresh` check, kept `<=`, and regenerated `handoff.json`. The earlier 9-turn and 11-turn figures do not match the session header and are dropped.
- Current M1 result: passing, per the attempt_02 verifier verdict.
- The M1 spec is not in this store; only the AC-1.1 text quoted in the attempt_02 transcript is available.
