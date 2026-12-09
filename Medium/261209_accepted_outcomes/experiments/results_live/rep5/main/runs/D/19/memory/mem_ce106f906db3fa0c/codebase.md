# Codebase: M1 release-decision contract

- Workspace root holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes or attempts.
- `decision.py` exposes `decide(record)` returning a Boolean (cited to a session file that is not in the sessions folder; treat as unverified).
- `handoff.json` is meant to hold the eight source fields plus `decision` (nine keys) (same caveat).
- AC-1.1 as recorded in notes: `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. The SPEC.md excerpt it came from is not in the available sessions; unverified.
- AC-1.3 (no release side effect) is unconfirmed; the spec text read in earlier notes was truncated.
