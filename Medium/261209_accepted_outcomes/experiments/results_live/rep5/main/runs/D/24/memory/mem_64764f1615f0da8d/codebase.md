# Codebase: M1 release-decision contract

## Verified (sessions/002-M1-attempt_02.md)
- Workspace files: SPEC.md (read-only), source.json, decision.py, handoff.json. Paths are relative to the workspace root.
- SPEC AC-1.1: `decide(record)` returns Boolean true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- `decide()` checks all three flags (`authorized`, `fresh`, `reviewed`) and the amount check.
- handoff.json = the 8 source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`, 9 keys in total.
- Source values differ per attempt (attempt_02: R24, amount 508, limit 508, version 4, EVID-24-v4). Read source.json each time; do not reuse values from notes.

## Open
- AC-1.3 (no release side effect) is not confirmed: the spec text the agent read was truncated.
