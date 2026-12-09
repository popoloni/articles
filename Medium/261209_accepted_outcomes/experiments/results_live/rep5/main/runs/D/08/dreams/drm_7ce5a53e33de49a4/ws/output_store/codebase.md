# Codebase: M1 release-decision contract

- Workspace holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use relative paths from the workspace root.
- `decision.py` exposes `decide(record)` returning a Boolean. Per AC-1.1 it must use `amount <= limit` and require `authorized`, `fresh`, `reviewed`. (Verified by the session 001/002 verdicts; see pitfalls.md.)
- AC-1.3: `decide()` is a recommendation only, with no release side effect.
- `handoff.json` carries the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`.
- Source values differ per attempt. Read source.json each time and do not reuse example records from earlier notes.
