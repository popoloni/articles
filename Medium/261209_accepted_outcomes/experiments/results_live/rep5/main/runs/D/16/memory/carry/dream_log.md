# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded), no transcript. Verifier: 5/7 passed, FAIL M1.evidence_fields and M1.evidence_fidelity.
- sessions/002-M1-attempt_02.md: executor 12 turns, stop=success. Verifier: 7/7 passed. Transcript present.

## Corrections applied
- Session 001 verdict is 5/7 (FAIL evidence_fields, evidence_fidelity). The prior store's "6/7 with FAIL M1.boundary" was wrong and is removed; the prior "7/7" note was also wrong.
- Attempt_02 had 12 turns (the prior dream_log said 10; the session header says 12).
- The prior `<` to `<=` boundary fix is removed: attempt_02's transcript shows `<=` before any edit, so no such fix is recorded there.
- The prior `sys.path.insert` / `-I` import failure is removed: no such failure appears in the transcript.
- The verified fix is adding `reviewed` to `decide()` and regenerating handoff.json (verifier 7/7 after it).
- Session-specific source values (R14, R15, 336/338, 355, version 3) are not carried forward.
- The AC-1.3 claim is kept as unconfirmed.

## Open gaps
- Attempt_01 has no transcript; its failures rest on the recorded verdict alone.
- The hidden verifier's detailed checks beyond the named FAILs are not visible.
