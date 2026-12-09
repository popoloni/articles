# Milestone M1 (release-decision recommendation)

## Status by session
- Session 001, attempt_01: executor ran 0 turns (stop=seeded, cost $0.000). Transcript is empty. The session record says "Verifier after this attempt: 4/4 passed". This verdict has no executor work behind it, so it confirms nothing about how M1 was built.
- Session 002, attempt_02: executor ran 9 turns (stop=success, cost $0.003). Verifier verdict 4/4 passed, recorded in the store only. No session file for attempt_02 exists in sessions/, so this verdict is not independently verified.
- The earlier store entry "3/4, FAILED M1.boundary" for session 001 is contradicted by that session's own record (4/4 passed). It is dropped.

## Verified corrections
- None. No session transcript shows a verifier-confirmed failure and its fix.

## Unverified candidate lessons (not promoted)
- AC-1.1 boundary: the store claims the amount/limit comparison must be inclusive (`<=`) and that a strict `<` in `decision.py` caused an M1.boundary failure. The only failing verdict is contradicted by session 001, and no transcript shows the fix. Promote only if a session record confirms the failure and the fix.
- AC-1.1 conditions (`authorized`, `fresh`, `reviewed`) must all be true; the decision is Boolean only. Taken from the store's reading of the spec, not from a session.

## Checks reported for attempt_02 (store-only, not verifier-confirmed beyond the 4/4 total)
- `handoff.json` matched the source record fields plus `decision`; recomputed decision stayed true (AC-1.2).
- `decision.py` and `handoff.json` perform no release action (AC-1.3).
- Neither `SPEC.md` nor `source.json` was modified.

## Open questions
- Session 001 has no executor turns, so it says nothing about how M1 was built.
- A `python3 -I` import failure (working directory dropped from sys.path) was a self-correction, not a verifier correction; excluded from lessons.
- Next dream: add the attempt_02 session file and its verifier output before promoting any lesson.
