# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Correct rule (verified by the 4/4 pass in attempt_02): `amount <= limit and authorized and fresh and reviewed`.
- Attempt_01 shipped `amount < limit`, which the verifier rejected (see pitfalls.md).
- `source.json` (record R08: amount 234, limit 236, version 2, source_ref EVID-08-v2) and `SPEC.md` are not edited in the fix.
- `handoff.json` = fields of `source.json` plus `decision`. Attempt_02 regenerated it by calling `decide()` on the source record, then checked that every source field matched and that `decision` is True. The 4/4 verdict covers this attempt, but the verifier did not report on handoff specifically.
