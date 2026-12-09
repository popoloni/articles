# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded). Verifier 5/7 passed; FAIL M1.evidence_fields, FAIL M1.evidence_fidelity.
- sessions/002-M1-attempt_02.md: executor 10 turns. Verifier 7/7 passed.

## Corrections applied
- Prior store said session 001 was 6/7 with FAIL M1.boundary. The session file says 5/7 with evidence failures and no boundary failure. Replaced; the boundary claim has no session source.
- Prior store said session 002 changed `<` to `<=`. The transcript shows decide() already used `<=`; the actual fixes were adding `reviewed` to decide() and to handoff.json. Replaced.
- Removed the "wrong path edit" note from workflow; the transcript shows edits to the correct workspace path.
- Dropped the R06 202/202 handoff entry again: no session supports it.

## Open gaps
- Session 001 has no transcript, so its failures are confirmed by the verifier verdict only.
- Session 002 transcript is shortened; its verdict comes from the session header.
