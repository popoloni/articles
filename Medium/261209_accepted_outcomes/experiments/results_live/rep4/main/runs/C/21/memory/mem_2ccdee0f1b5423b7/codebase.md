# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Earlier notes give the form `bool(amount <= limit and authorized and fresh and reviewed)` and cite SPEC AC-1.1 and an attempt_02 transcript. Neither the spec nor that transcript is in the sessions here; confirm against `decision.py` and `SPEC.md`.
- `handoff.json` should hold the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`, matching `decide()` run on `source.json`.
- `source.json` differs between runs. Read it from the workspace; do not reuse record values from notes.
- SPEC AC-1.3 (per earlier notes, unchecked): the workspace performs no release action; output is a recommendation only.
