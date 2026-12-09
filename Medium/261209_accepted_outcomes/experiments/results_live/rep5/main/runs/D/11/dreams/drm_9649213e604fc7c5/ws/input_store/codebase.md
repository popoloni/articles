# Codebase: M1 release-decision contract

- Workspace holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- `decision.py` exposes `decide(record)` returning a Boolean. Per AC-1.1 it requires `amount <= limit` and `authorized`, `fresh`, `reviewed`. It is a pure function with no release side effect (AC-1.3).
- `handoff.json` carries the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision` from `decide()`.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes.
- Attempt_02 source (for reference only): id R10, amount 269, limit 270, all flags true, version 2, source_ref EVID-10-v2.
