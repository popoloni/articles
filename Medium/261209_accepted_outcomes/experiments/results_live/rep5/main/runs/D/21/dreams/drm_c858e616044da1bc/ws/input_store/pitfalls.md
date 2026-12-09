# Pitfalls (verified corrections only)

## Boundary check on amount == limit (verified)
- Verifier verdict for sessions/001-M1-attempt_01.md: 6/7 passed, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). The session's transcript is empty (seeded, 0 turns), so the code cause is not read from it.
- sessions/002-M1-attempt_02.md: decision.py compared `amount < limit`; the agent changed it to `amount <= limit` per AC-1.1. Verifier verdict after that attempt: 7/7 passed.
- Lesson: an inclusive limit check must use `<=`. Test amount == limit explicitly before reporting.

## Withdrawn earlier claim
- The previous store's note that attempt_01 scored 7/7 was wrong. The session file records 6/7 with FAIL M1.boundary. This is corrected here.

## Removed as unverified
- Claims of a stale handoff `version`, a missing `fresh` check in decide(), and a `python3 -I` import failure. No available session supports them.
