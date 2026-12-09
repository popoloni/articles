# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. It returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true (AC-1.1).
- `handoff.json` carries the source fields unchanged (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`.
- Regenerate `handoff.json` from `source.json` after changing `decide`, so the stored decision matches the corrected logic. Attempt_02 did this and it passed.
- Observed record: R02, amount 132, limit 134, all flags true, decision true. The sessions do not show other records.
- The agent did not run the verifier's hidden tests in attempt_02. Its own inline checks covered the boundary and each failing flag.
