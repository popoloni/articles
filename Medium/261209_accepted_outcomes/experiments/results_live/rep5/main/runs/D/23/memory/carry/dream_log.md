# Dream log

## Sources reviewed
- input_store/: codebase.md, pitfalls.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: 0 turns (seeded), verifier 6/7, FAIL M1.evidence_fidelity only.
- sessions/002-M1-attempt_02.md: 10 turns, success, verifier 7/7. Before-state: decide() missed `fresh`; handoff.json had version 3 vs source version 4.

## Corrections applied
- attempt_01 verdict restored to 6/7 with only M1.evidence_fidelity failing. The 5/7 verdict and M1.evidence_fields failure have no support in session 001.
- Codebase values corrected: attempt_02 used R22, 473, 474, version 4, EVID-22-v4 (not R21/457).
- Pitfalls corrected: the `fresh` omission and the stale version were both in attempt_02's before-state, so earlier removal was wrong. `reviewed` was not missing from handoff.json.
- workflow.md: attempt_02 used `ls -la`, not Glob.
- Boundary lesson stays removed: no session records an M1.boundary verdict.

## Open gaps
- AC-1.3 (no release side effect) is unconfirmed; spec text was truncated.
- The hidden verifier's detailed checks are not visible; only verdicts are known. The 6/7 to 7/7 change is recorded but its exact cause is not isolated.
