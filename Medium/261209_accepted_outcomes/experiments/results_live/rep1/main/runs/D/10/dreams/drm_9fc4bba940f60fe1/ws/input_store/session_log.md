# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: 0 turns, 0 s, stop=seeded, cost $0.000. No transcript, so no agent work is recorded.
- Verifier after attempt (session file): 5/7 passed.
  - FAIL M1.evidence_fields: missing evidence fields, including `reviewed`.
  - FAIL M1.evidence_fidelity: stale or missing evidence; source record not preserved.
- CONFLICT: earlier store notes said 6/7 with `FAIL M1.boundary`. The session file does not contain that line. Treat the 5/7 session-file verdict as the record. The boundary-failure claim is unverified.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 8 turns per session file (store said 10 turns, 14 s, cost $0.004; turn count conflicts, other figures match).
- Agent rewrote `decision.py` so `decide()` checks `reviewed` and uses `<=`. It regenerated handoff.json from source.json by script, copying all fields.
- Agent ran boundary and failure checks (all passed). It did not run the independent verifier itself.
- Verifier after attempt: 7/7 passed. This is the verified confirmation of the fix.

## Pattern across attempts
- Verified M1 failures came from two things: `decide()` not requiring `reviewed`, and a handoff missing `reviewed`.
- Verified fix: correct `decide()` plus a script-regenerated handoff. Verifier then passed 7/7.
- Open: whether the original amount test was `<` (unverified). Verifier verdicts are the verified facts.
