# Pitfalls (verified corrections only)

## Handoff must mirror source.json exactly (verified)
- sessions/001-M1-attempt_01.md: verifier 6/7 after a seeded attempt with 0 turns. The only recorded failure is M1.evidence_fidelity ("preserve the current source record exactly").
- sessions/002-M1-attempt_02.md, before-state: `handoff.json` carried `version: 3` while source.json had `version: 4`. Attempt_02 regenerated handoff.json from source.json and the verifier recorded 7/7.
- Lesson: copy every source field into handoff.json from the current source.json, including version and source_ref. Do not carry values over from earlier attempts.

## decide() must check all of AC-1.1 (verified)
- sessions/002-M1-attempt_02.md, before-state: `decide()` checked `amount <= limit`, `authorized`, and `reviewed`, but omitted `fresh`. Attempt_02 added `fresh`; the verifier then recorded 7/7.
- Lesson: decide() must test amount <= limit and all of authorized, fresh, reviewed.

## Not supported (removed)
- Attempt_01 verdict of 5/7 with M1.evidence_fields failure: session 001 records 6/7 with only M1.evidence_fidelity failing.
- Claims that `reviewed` was missing from handoff.json: the attempt_02 before-state already contains `reviewed`.
- Boundary (`<` vs `<=`) failure: no session records an M1.boundary verdict.
- A `python3 -I` import failure: attempt_02's local check ran under `-I -B` and printed True.
