# Codebase: M1 release-decision contract

- Workspace holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- `decision.py` exposes `decide(record)` returning a Boolean. Per AC-1.1 it requires `amount <= limit` and `authorized`, `fresh`, `reviewed` (carried from the prior store; SPEC.md not re-read this run). It is a pure function with no release side effect (AC-1.3, same source).
- `handoff.json` carries the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision` from `decide()`.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes or earlier attempts.
