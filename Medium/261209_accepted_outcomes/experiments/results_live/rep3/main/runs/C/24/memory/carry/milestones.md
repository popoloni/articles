# Milestone M1: release-decision recommendation

## Status
- Verified correction: `002-M1-attempt_02`. The store records 11 executor turns, stop=success, and verifier 4/4. Its transcript is NOT in this run's sessions/ (only 001 is), so it was not re-checked in this dream.
- Not evidence: `001-M1-attempt_01`. Seeded state, 0 executor turns, no transcript. Its verdict conflicts across records (3/4 in the old store, 4/4 in the session header), and neither describes the agent's code. Treat it as unresolved.

## Spec (AC-1.1, as quoted in the 002 transcript)
- `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all True. Equality is allowed.
- SPEC.md lives in the working directory. Read it there; it is not to be edited.

## Verified correction (002)
- `decision.py`: change `amount < limit` to `amount <= limit` in `decide()`. Keep the authorized, fresh, and reviewed checks as they were.
- `handoff.json`: regenerate from `source.json` with `decision = decide(source)`, keeping all source fields.
- Checks that passed: equal amount with all flags true gives True; amount above limit gives False; each flag set to False gives False.
- The seeded source record (R20: amount 438, limit 440, all flags true) is below the limit, so it does not exercise the boundary.
