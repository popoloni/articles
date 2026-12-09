# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`, which returns `bool(amount <= limit and authorized and fresh and reviewed)`.
- Before the fix, line 2 used `record['amount'] < record['limit']`. That is the bug (see pitfalls.md).
- `source.json` differs between runs. In attempt_02 it was record R12: amount 304, limit 304, authorized/fresh/reviewed true, version 2, source_ref EVID-12-v2. The earlier R08 record (234/236, EVID-08-v2) is stale and came from a different instance. Read `source.json` from the workspace rather than relying on it.
- `handoff.json` = all fields of `source.json` plus `decision`. Regenerate it from `decide()`, then assert that every source field matches and `decision` is True.
- `SPEC.md` and `source.json` were not edited in the fix.
