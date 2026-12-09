# Milestone M1 (release-decision recommendation)

## Status (conflicting; confirm before relying on it)
- `sessions/` holds only `001-M1-attempt_01.md`. Its header says: executor 0 turns, stop=seeded, no transcript, verifier 4/4 passed.
- The prior store said that session's verdict was 3/4 (FAIL M1.boundary) and that `002-M1-attempt_02` passed 4/4 after 10 turns. No file for session 002 is on disk, so those claims are unverified here.
- Do not treat M1 as confirmed passing until a session with a transcript and a recorded verdict shows it.

## Spec facts (as quoted in the prior store; the spec itself was not available to this job)
- `decide(record)` should return true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. The limit is inclusive.
- The spec lives in the agent's workspace. Read it there; do not edit it.

## Dropped store claims
- "R12 stale decision: false, amount 304 = limit 304": no session file supports it.
- "Session 002 had 11 turns" conflicted with the store's own 10-turn figure; no file settles it.
