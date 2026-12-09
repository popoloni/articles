# Codebase: M1 release-decision contract

- Workspace root holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes or attempts.
- `decision.py` exposes `decide(record)` returning a Boolean. Seen in sessions/002-M1-attempt_02.md.
- `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision` (nine keys). Seen in sessions/002-M1-attempt_02.md.
- AC-1.1 (verified in the SPEC.md excerpt read in sessions/002-M1-attempt_02.md): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- AC-1.3 (no release side effect) is still unconfirmed; the spec text read in sessions was truncated.
