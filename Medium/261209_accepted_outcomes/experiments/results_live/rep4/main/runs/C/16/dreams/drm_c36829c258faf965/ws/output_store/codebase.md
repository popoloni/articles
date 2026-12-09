# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Per SPEC AC-1.1 it returns `bool(amount <= limit and authorized and fresh and reviewed)`. Confirm against the workspace file.
- `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`.
- `source.json` differs between runs. Read it from the workspace; do not reuse record values from notes.
