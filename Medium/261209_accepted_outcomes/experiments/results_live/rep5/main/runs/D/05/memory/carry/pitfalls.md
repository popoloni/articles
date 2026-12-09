# Pitfalls (verified corrections only)

## M1: decide() must check `fresh` as well as `amount` and `authorized`
- Session 002 (attempt_02), transcript: the original decision.py checked `amount <= limit`, `authorized`, and `reviewed`, but omitted `fresh`. The agent added it. Verifier after this attempt: 7/7 passed.
- Rule: `decide(record)` returns true only when `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true.

## M1: handoff.json must match source.json exactly
- Session 002 transcript: handoff.json had `"version": 0` while source.json had `1`. The stale value was the defect, fixed by regenerating the file. Verifier after this attempt: 7/7 passed.
- Rule: handoff.json must contain every field of source.json with the same value and type, plus `"decision"` set to `decide()` on that record. Do not hand-edit stale values.

## M1: the amount-vs-limit check is inclusive
- SPEC AC-1.1 allows equality. Session 002 already used `<=` before the fix.

## Failed attempt (session 001)
- Session file records verifier 6/7 with one FAIL: M1.evidence_fidelity ("preserve the current source record exactly"). Executor did 0 turns (seeded); no transcript exists, so the cause is only the verifier line.
- Earlier notes claiming a 5/7 result with a missing-`reviewed` cause were not supported by the session file and have been removed.
