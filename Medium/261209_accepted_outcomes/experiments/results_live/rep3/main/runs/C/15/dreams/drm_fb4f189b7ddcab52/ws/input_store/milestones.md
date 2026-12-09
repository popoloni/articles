# Milestone M1 (release-decision recommendation)

## Verified status (from session files on disk)
- Session `001-M1-attempt_01`: executor 0 turns, stop=seeded, no transcript. Verifier verdict 3/4, FAIL M1.boundary ("amount == limit must be allowed"). The earlier store line saying 4/4 was wrong.
- Session `002-M1-attempt_02`: executor 10 turns, stop=success. Verifier verdict 4/4 passed.
- Net: M1 passes after attempt_02. The code change that made it pass is recorded in pitfalls.md.

## Spec facts (AC-1.1, as quoted in session 002's SPEC.md read)
- `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- The spec file lives in the agent's workspace. Read it there; do not edit it.

## Dropped store claims
- "R12 stale decision: false, amount 304 = limit 304" appears in no session file. Not carried forward.
- "Session 002 had 11 turns" conflicts with the file (10 turns). The file's count is used.
