# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Required form (SPEC AC-1.1, confirmed by the attempt_02 transcript): `bool(amount <= limit and authorized and fresh and reviewed)`.
- `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`. It must match `decide()` run on `source.json`.
- `source.json` differs between runs. Read it from the workspace; do not reuse record values from notes.
- SPEC AC-1.3 (per earlier notes, not checked against SPEC.md): the workspace performs no release action; output is a recommendation only.
