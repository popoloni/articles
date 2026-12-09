# Codebase: M1 release-decision contract

- Workspace root holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- Source values change per attempt (attempt_02 used id R20, amount 438, limit 440). Read source.json each time; do not reuse values from earlier notes or attempts.
- `decision.py` exposes `decide(record)` returning a Boolean. Verified in sessions/002-M1-attempt_02.md, where the file's only function is `decide` and its return line compares amount to limit.
- AC-1.1 (verified from the SPEC.md text read in sessions/002-M1-attempt_02.md): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- `handoff.json` holds the eight source fields plus `decision` (nine keys). Verified in attempt_02's final file.
- AC-1.3 (no release side effect) is still unconfirmed; the spec text shown in the transcript was truncated.
