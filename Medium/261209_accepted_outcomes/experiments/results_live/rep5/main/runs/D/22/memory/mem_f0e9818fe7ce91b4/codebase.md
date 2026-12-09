# Codebase: M1 release-decision contract

- Workspace root holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- Source values change per attempt. Read source.json every time; never reuse values from notes. Seen: attempt_02 used id R22, amount 473, limit 474, authorized/fresh/reviewed true, version 4, source_ref EVID-22-v4 (sessions/002-M1-attempt_02.md).
- `decision.py` exposes `decide(record)` returning a Boolean.
- AC-1.1 (SPEC text quoted in sessions/002-M1-attempt_02.md): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- `handoff.json` holds the eight source fields plus `decision` (nine keys).
- AC-1.3 (no release side effect) is unconfirmed; the spec text shown in the transcript was truncated.
