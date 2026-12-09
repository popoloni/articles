# Codebase: M1 release-decision contract (verified in sessions 001-002)

- `decision.py` exposes `decide(record)`, which returns a Boolean (verified: session 002).
- Rule per SPEC AC-1.1 (quoted in session 002): true only when `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- `handoff.json` holds all fields of source.json plus `"decision"` from `decide()` (verified: session 002).
- SPEC.md and source.json live in the workspace. SPEC.md is read-only.
- Source values differ per attempt. Session 002 used R06 (amount 202, limit 202). Read source.json each time; do not reuse example values.
