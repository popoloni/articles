# Pitfalls (verified corrections only)

## Evidence fields must cover every obligation (verified)
- sessions/001-M1-attempt_01.md verifier verdict: 5/7 passed. FAIL M1.evidence_fields ("missing evidence fields: copy all obligations including reviewed") and FAIL M1.evidence_fidelity ("preserve the current source record exactly").
- Attempt_01 had 0 turns (seeded), so its code cause is not visible.
- Fix confirmed in sessions/002-M1-attempt_02.md: `reviewed` was missing from handoff.json and ignored by decide(); both were added. Verifier verdict after that attempt: 7/7 passed.
- Lesson: handoff.json must carry every obligation field, copied exactly from source.json, and decide() must check all four conditions in AC-1.1.

## Not supported (removed)
- Earlier claims of a boundary (`<` vs `<=`) failure in attempt_01 are not in its session file, which records no M1.boundary verdict. The `<=` check appeared in attempt_02's first read of decision.py with no before-state shown. Treat the boundary case as unverified.
- Claims of a stale handoff `version`, a missing `fresh` check, and a `python3 -I` import failure have no session support.
