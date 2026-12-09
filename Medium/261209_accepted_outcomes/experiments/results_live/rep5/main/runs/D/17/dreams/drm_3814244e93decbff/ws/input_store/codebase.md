# Codebase: M1 release-decision contract

- Workspace root holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- `decision.py` exposes `decide(record)` returning a Boolean. AC-1.1 (quoted in attempt_02's transcript of SPEC.md): true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- Attempt_02 started with a `decide()` that omitted `fresh`; `reviewed` was already present. Adding `fresh` was part of that attempt's fix.
- `handoff.json` carries the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`: nine keys in total.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes or attempts.
- AC-1.3 (no release side effect) is unconfirmed: the spec text in the transcript was truncated.
