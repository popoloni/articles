# Codebase: M1 release-decision contract

- Workspace root holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes or attempts.
- Carried forward, not re-observed in current sessions: `decision.py` exposes `decide(record)` returning a Boolean, and `handoff.json` holds the eight source fields plus `decision` (nine keys).
- Carried forward, unverified: AC-1.1 (true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true; equality allowed). Check against SPEC.md before relying on it.
- AC-1.3 (no release side effect) is unconfirmed; the spec text available to earlier notes was truncated.
