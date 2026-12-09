# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Per SPEC AC-1.1 it returns `bool(amount <= limit and authorized and fresh and reviewed)`. attempt_01 had `<` in place of `<=`, which the verifier failed; attempt_02 corrected it. Confirm against the workspace file.
- `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`. It must be consistent with `decide()` on `source.json`.
- `source.json` differs between runs. Read it from the workspace; do not reuse record values from notes.
- `SPEC.md` AC-1.3: nothing in the workspace performs a release action; the output is a recommendation only.
