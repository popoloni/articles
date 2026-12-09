# Milestone M1 (release-decision recommendation)

## Status by session
- Session 001, attempt_01: executor ran 0 turns (stop=seeded, cost $0.000). Verifier verdict: 3/4 passed. FAILED M1.boundary: amount == limit must be allowed when all other conditions hold. (Supersedes the earlier "4/4 pass" entry, which the session record contradicts.)
- Session 002, attempt_02: executor ran 9 turns (stop=success, cost $0.003). Verifier verdict: 4/4 passed.

## Verified correction (from the failing-then-passing pair)
- The M1.boundary failure in attempt_01 was caused by a strict `<` comparison in `decision.py`, where SPEC AC-1.1 requires `<=` (equality allowed).
- attempt_02 changed the comparison to `record['amount'] <= record['limit']` and the verifier then passed 4/4. This is the verified fix.
- Lesson: for AC-1.1, the amount/limit check is inclusive. Do not use `<`.
- The other AC-1.1 conditions (`authorized`, `fresh`, `reviewed`) must all be true; the decision is a Boolean only.

## Checks that held in attempt_02 (not verifier-confirmed beyond the 4/4 total)
- `handoff.json` already matched the source record fields plus `decision`; the recomputed decision stayed true (AC-1.2).
- No release action is performed by `decision.py` or `handoff.json` (AC-1.3).
- Neither `SPEC.md` nor `source.json` was modified.

## Open questions
- Session 001 has no executor turns, so it gives no evidence about how M1 was built; the 3/4 result only describes the seeded state.
- Not verified and not curated: a Python check run with `python3 -I` failed to import the local module because `-I` removes the working directory from sys.path. The agent worked around it with an explicit sys.path insert. This was a self-correction, not a verifier correction, so it is left out of the lessons.
- Future sessions should be checked for verifier verdicts before adding further lessons.
