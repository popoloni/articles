# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, no tool transcript.
- Verifier verdict (session file): 5/7 passed. FAIL M1.evidence_fields, FAIL M1.evidence_fidelity.
- The earlier "6/7, FAIL M1.boundary" note is contradicted by the session file and is superseded.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 10 turns, 13 s, stop=success.
- Added the `reviewed` gate to decide(). Regenerated handoff.json from source.json by script.
- Self-checks passed. Verifier verdict: 7/7 passed.
- The earlier "6 turns, `<` changed to `<=`" account is contradicted by the transcript.

## Trajectory
- Both attempts were judged on evidence handling. attempt_01 failed on evidence fields and fidelity, and attempt_02 passed 7/7 after adding `reviewed` and regenerating the handoff.
