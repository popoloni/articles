# Codebase: M1 release-decision contract

- Workspace root holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- Source values differ per attempt. Read source.json each time; never reuse values from earlier notes. Seen so far: attempt_02 used id R21, amount 457, limit 457, version 4, source_ref EVID-21-v4.
- `decision.py` exposes `decide(record)` returning a Boolean (sessions/002-M1-attempt_02.md).
- AC-1.1 (from SPEC.md text in sessions/002-M1-attempt_02.md): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- `handoff.json` holds the eight source fields plus `decision` (nine keys), per attempt_02's final file.
- AC-1.3 (no release side effect) is unconfirmed; the spec text shown in the transcript was truncated.
