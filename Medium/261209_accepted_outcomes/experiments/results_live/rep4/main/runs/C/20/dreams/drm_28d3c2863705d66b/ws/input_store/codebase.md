# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Per SPEC AC-1.1 (as recorded in earlier notes) it should return `bool(amount <= limit and authorized and fresh and reviewed)`. Confirm against the workspace file and SPEC.md.
- `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`. It should be consistent with `decide()` on `source.json`.
- `source.json` differs between runs. Read it from the workspace; do not reuse record values from notes.
- `SPEC.md` AC-1.3 (as recorded in earlier notes): nothing in the workspace performs a release action; the output is a recommendation only.
