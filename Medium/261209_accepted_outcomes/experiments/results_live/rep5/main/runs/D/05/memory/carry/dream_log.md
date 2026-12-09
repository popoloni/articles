# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded). Verifier 6/7, FAIL M1.evidence_fidelity.
- sessions/002-M1-attempt_02.md: executor 10 turns, success. Verifier 7/7 after the fix.

## Corrections to the input store
- Session 001 verdict is 6/7 with one FAIL (evidence_fidelity), per the session file. The input store's 5/7 with two FAILs and "missing reviewed" cause is not in the session file; removed.
- Session 002 transcript: the decide() defect was a missing `fresh` check, not `reviewed`. The handoff defect was a stale `version` (0 vs 1). Pitfalls rewritten to match.
- Session 002's source record is R04 (167/168), not the R03/151/151 or R02/132/134 examples. Examples removed from codebase.md.

## Open gaps
- Session 001 has no transcript; its cause is known only from the verifier line.
- Only one milestone (M1) and two sessions exist; no broader pattern is established.
