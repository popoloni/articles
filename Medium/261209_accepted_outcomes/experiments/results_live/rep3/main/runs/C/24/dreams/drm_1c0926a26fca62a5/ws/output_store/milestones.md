# Milestone M1: release-decision recommendation

## Status
- Verified correction: `002-M1-attempt_02`. Its transcript is on disk (sessions/002-M1-attempt_02.md): 7 executor turns, stop=success, verifier 4/4 passed. This supersedes the earlier note of 11 turns and "transcript absent".
- Not evidence: `001-M1-attempt_01`. Seeded state, 0 executor turns, no agent code. Its verifier verdict is 3/4 (session header); the one failure is M1.boundary. The earlier 3/4 vs 4/4 conflict is resolved in favour of 3/4.

## Spec (AC-1.1, as quoted in the 002 transcript)
- `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all True. Equality is allowed.
- SPEC.md lives in the working directory. Read it there; it is not to be edited.

## Verified correction (002)
- `decision.py`: change `amount < limit` to `amount <= limit` in `decide()`. Keep the authorized, fresh, and reviewed checks as they were.
- `handoff.json`: regenerate from `source.json` with `decision = decide(source)`, keeping all source fields.
- Checks that passed: equal amount with all flags true gives True; amount above limit gives False; each flag set to False gives False.

## Source record (corrected)
- The source record in 002 is R24 (amount 508, limit 508, all flags true, version 4, source_ref EVID-24-v4). It sits exactly on the boundary. The earlier note naming R20 (438 vs 440) is contradicted by the transcript and is dropped.
