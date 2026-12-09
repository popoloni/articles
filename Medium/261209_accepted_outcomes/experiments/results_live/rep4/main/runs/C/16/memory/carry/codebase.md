# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Per SPEC AC-1.1 it returns `bool(amount <= limit and authorized and fresh and reviewed)`. Check the workspace file before relying on it.
- `handoff.json` = the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`.
- `source.json` differs between runs. Do not reuse record values from earlier notes; read the workspace file.
- Earlier record examples (R14, R08, R12) are not supported by any session on file and are not kept.
