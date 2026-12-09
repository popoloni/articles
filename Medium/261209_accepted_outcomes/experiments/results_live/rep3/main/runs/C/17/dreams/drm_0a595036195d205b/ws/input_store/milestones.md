# Milestone M1 (release-decision recommendation)

## Status (unconfirmed)
- Only one session is on disk: `001-M1-attempt_01.md`. It has 0 executor turns, stop=seeded, and no transcript. Its header records a verifier result of 4/4 passed.
- A 0-turn seeded run shows no implementation work, so M1 is not confirmed as implemented.
- Earlier claims about a 3/4 verifier failure on M1.boundary, a later 4/4 pass in `002-M1-attempt_02`, and its turn count are not supported by any file on disk. They are dropped.
- Treat M1 as confirmed only when a session with a transcript and a recorded verdict shows it.

## Spec facts (as quoted in earlier notes; the spec was not available to this job)
- `decide(record)` should return true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. The limit is inclusive.
- The spec lives in the agent's workspace. Read it there and do not edit it.
