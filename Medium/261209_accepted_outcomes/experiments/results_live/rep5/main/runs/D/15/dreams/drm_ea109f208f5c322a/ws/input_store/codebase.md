# Codebase: M1 release-decision contract

- Workspace holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- `decision.py` exposes `decide(record)` returning a Boolean. AC-1.1 (quoted in attempt_02's transcript of SPEC.md): true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- `handoff.json` carries the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision` from `decide()`; nine keys in total.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes or attempts.
