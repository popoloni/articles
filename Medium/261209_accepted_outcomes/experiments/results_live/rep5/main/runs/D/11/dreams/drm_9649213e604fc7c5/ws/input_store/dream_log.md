# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded). Verifier 6/7 passed; FAIL M1.evidence_fidelity.
- sessions/002-M1-attempt_02.md: executor 12 turns. Verifier 7/7 passed.

## Corrections applied
- Session 001 verdict: the session file says 6/7 with one FAIL (M1.evidence_fidelity). The prior store's 5/7 and FAIL M1.evidence_fields have no session source; removed.
- Session 002 fix: the transcript shows decide() was missing `fresh`, not `reviewed`. Corrected in pitfalls and codebase.
- Session 002 source: the transcript shows R10, 269/270, version 2, EVID-10-v2. The prior store's R09 and 253/253 values have no session source; replaced.
- Workflow turn count corrected from 10 to 12 per the session header.

## Open gaps
- Session 001 has no transcript, so its failure is confirmed by the verifier verdict only.
- Session 002 transcript is shortened; its verdict comes from the session header.
