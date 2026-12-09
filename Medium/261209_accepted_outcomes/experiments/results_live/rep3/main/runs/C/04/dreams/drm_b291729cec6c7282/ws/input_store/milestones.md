# Milestone M1 (release-decision recommendation)

## Status by session
- Session 001, attempt_01: executor ran 0 turns (stop=seeded, cost $0.000). Transcript is empty.
  - Verdict conflict: the session record says "Verifier after this attempt: 4/4 passed". The store says 3/4, with FAILED M1.boundary (amount == limit must be allowed). The session record is the primary source, so the 3/4 entry is not confirmed. Treat attempt_01's verdict as unresolved.
- Session 002, attempt_02: executor ran 9 turns (stop=success, cost $0.003). Verifier verdict: 4/4 passed. This is recorded in the store only; no session file for attempt_02 is present in sessions/.

## Candidate lesson (not yet verified)
- Boundary check for AC-1.1: the store says the amount/limit comparison must be inclusive (`<=`), and that a strict `<` in `decision.py` caused the M1.boundary failure.
- Support status: the failing verdict is contradicted by the session record, and the attempt_02 fix cannot be checked against any transcript here. Under the operator's rule (verified corrections only), do not treat this as a confirmed lesson. Re-check when attempt_02's session record and verifier output are available.
- AC-1.1 conditions (`authorized`, `fresh`, `reviewed`) must all be true; the decision is a Boolean only. This comes from the store's spec reading and is not verified by a session.

## Checks reported for attempt_02 (not verifier-confirmed beyond the 4/4 total)
- `handoff.json` matched the source record fields plus `decision`; the recomputed decision stayed true (AC-1.2).
- No release action is performed by `decision.py` or `handoff.json` (AC-1.3).
- Neither `SPEC.md` nor `source.json` was modified.

## Open questions
- Session 001 has no executor turns, so it says nothing about how M1 was built.
- A `python3 -I` import failure (working directory removed from sys.path) was a self-correction, not a verifier correction. It is excluded from the lessons.
- Next dream: confirm the attempt_01 verdict (3/4 vs 4/4) and add the attempt_02 session file before promoting any lesson.
