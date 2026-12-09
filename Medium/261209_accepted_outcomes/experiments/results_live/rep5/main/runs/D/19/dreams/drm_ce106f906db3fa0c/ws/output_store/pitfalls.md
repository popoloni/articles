# Pitfalls (verified corrections only)

## Verdicts
- sessions/001-M1-attempt_01.md: verifier 7/7 passed. The session has 0 turns and an empty transcript (seeded), so no code-level cause can be read from it.
- The earlier note "attempt_01: 6/7, FAIL M1.boundary" is not supported by that session file and is withdrawn.
- attempt_02: the session file is not in sessions/. Its 7/7 verdict, the removal of `<` in favour of `<=`, and the boundary lesson rest on notes only.

## Candidate (unverified) lesson
- Boundary case: notes claim strict `<` fails when amount == limit and `<=` fixes it. No available session shows this. Do not treat as a rule until a transcript confirms it.

## Removed as unverified
- Claims of a stale handoff `version`, a missing `fresh` check in decide(), and a `python3 -I` import failure. No available session supports them.
