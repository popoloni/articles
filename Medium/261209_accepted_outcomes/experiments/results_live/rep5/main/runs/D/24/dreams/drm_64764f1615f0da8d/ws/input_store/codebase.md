# Codebase: M1 release-decision contract

## Verified in this batch
- sessions/001-M1-attempt_01.md is a seeded attempt with 0 turns. It records no file contents, source values, or code changes.

## Carried forward, NOT re-verified in this batch
- Workspace layout: SPEC.md (read-only), source.json, decision.py, handoff.json, paths relative to the workspace root.
- `decide(record)` returns a Boolean.
- AC-1.1 (from the prior store's quote of the spec): `decide` is true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true.
- `handoff.json` holds the eight source fields plus `decision` (nine keys).
- Source values change per attempt; read source.json each time and do not reuse values from notes.
- AC-1.3 (no release side effect) is unconfirmed; the spec text was truncated.
