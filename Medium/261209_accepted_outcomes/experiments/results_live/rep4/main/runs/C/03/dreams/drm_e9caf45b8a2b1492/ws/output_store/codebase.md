# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Per AC-1.1 it returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. The `<=` form is carried over from the verified boundary correction (see pitfalls.md).
- `handoff.json` carries the source fields unchanged (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`.
- Regenerate `handoff.json` from `source.json` after changing `decide`, so the stored decision matches the corrected logic. The prior log reports this worked once; not re-checked in this run.
- Observed record (prior log): R02, amount 132, limit 134, all flags true, decision true. The current session file does not show other records.
