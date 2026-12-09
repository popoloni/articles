# Pitfalls (verified corrections only)

## Boundary off-by-one in decide() (verified across two attempts)
- sessions/001-M1-attempt_01.md: verifier 6/7, FAIL M1.boundary. Required: amount == limit must be allowed when all other conditions hold.
- The cause in attempt_01's code was the strict `<` comparison in `decide`.
- sessions/002-M1-attempt_02.md: changed `<` to `<=`, regenerated handoff.json from source.json, and the verifier passed 7/7.
- Lesson: for AC-1.1, use `amount <= limit`. Strict `<` fails the equality case.

## Attempt verdicts
- attempt_01: 6/7 (verified). The earlier "7/7" note contradicted the session file and is withdrawn.
- attempt_02: 7/7 (verified, 9 turns). The hidden verifier's detailed checks are not visible.

## Removed as unverified
- Earlier notes claimed a stale handoff `version`, a missing `fresh` check in decide(), and a `python3 -I` import failure. The attempt_02 transcript does not show these: decision.py already checks `fresh`, and the handoff `version` (3) matches source.json. They are not kept.
