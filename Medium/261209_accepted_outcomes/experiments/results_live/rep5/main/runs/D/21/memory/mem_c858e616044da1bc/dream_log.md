# Dream log

## Sources reviewed
- input_store/: codebase.md, pitfalls.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: 0 turns (seeded), verifier 5/7 (FAIL M1.evidence_fields, FAIL M1.evidence_fidelity).
- sessions/002-M1-attempt_02.md: 10 turns, success, verifier 7/7 after fixing decide() (reviewed) and handoff.json (reviewed field added).

## Corrections applied
- attempt_01 verdict corrected to 5/7 with evidence_fields and evidence_fidelity failures. Prior notes saying 6/7 with FAIL M1.boundary, and 7/7, were both wrong.
- Boundary lesson removed: no session records an M1.boundary failure or a `<` to `<=` change.
- Codebase note corrected: attempt_02 used R21, 457, 457, not R20, 438, 440. Turn count corrected from 11 to 10.
- Stale-version, missing-fresh, and `python3 -I` claims stay removed.

## Open gaps
- AC-1.3 (no release side effect) is unconfirmed; spec text was truncated.
- The hidden verifier's detailed checks are not visible; only verdicts are known.
