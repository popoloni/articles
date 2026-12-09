# Milestone M1: release-decision recommendation

## Status
- Verified: `002-M1-attempt_02`. Transcript is on disk, executor ran 11 turns (stop=success), verifier recorded 4/4 passed. Verdict is consistent with the transcript.
- Not evidence: `001-M1-attempt_01`. Seeded state, 0 executor turns, no transcript. Its verifier verdict is 3/4 with FAIL M1.boundary ("amount == limit must be allowed"). This is a baseline showing the seeded code fails the boundary case.
- Corrections to the old store: 002's transcript is present in sessions/ (the old store said it was missing). The 001 file records 3/4, not 4/4.

## Spec (AC-1.1, as quoted in the 002 transcript)
- `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all True. Equality is allowed.
- SPEC.md lives in the working directory. Read it there and do not edit it.

## Verified correction (002)
- `decision.py`: change `amount < limit` to `amount <= limit` in `decide()`. Keep the authorized, fresh, and reviewed checks as they were.
- `handoff.json`: regenerate from `source.json` with `decision = decide(source)`, keeping all source fields.
- Checks that passed: equal amount with all flags true gives True; amount above limit gives False; each flag set to False gives False.
- Seeded source record (R20: amount 438, limit 440, all flags true) is below the limit, so it does not exercise the boundary. The boundary is covered by the verifier and by the checks above.
