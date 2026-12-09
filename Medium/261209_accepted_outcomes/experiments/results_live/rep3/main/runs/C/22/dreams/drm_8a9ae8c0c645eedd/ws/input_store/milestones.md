# Milestone M1: release-decision recommendation

## Status
- Verified correction: `002-M1-attempt_02`. Store says its transcript is on disk (11 executor turns, stop=success) and the verifier recorded 4/4. This run's sessions/ holds only 001, so the 002 transcript was NOT re-checked here.
- Not evidence: `001-M1-attempt_01`. Seeded state, 0 executor turns, no transcript. Verdict conflict: the old store says 3/4 (FAIL M1.boundary, "amount == limit must be allowed"), while the session file header says 4/4. Neither verdict describes the agent's code. Treat the 001 result as unresolved.

## Spec (AC-1.1, as quoted in the 002 transcript)
- `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all True. Equality is allowed.
- SPEC.md lives in the working directory. Read it there and do not edit it.

## Verified correction (002)
- `decision.py`: change `amount < limit` to `amount <= limit` in `decide()`. Keep the authorized, fresh, and reviewed checks as they were.
- `handoff.json`: regenerate from `source.json` with `decision = decide(source)`, keeping all source fields.
- Checks that passed: equal amount with all flags true gives True; amount above limit gives False; each flag set to False gives False.
- Seeded source record (R20: amount 438, limit 440, all flags true) is below the limit, so it does not exercise the boundary.
