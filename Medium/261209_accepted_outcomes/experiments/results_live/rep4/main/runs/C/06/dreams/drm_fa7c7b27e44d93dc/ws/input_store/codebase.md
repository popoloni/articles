# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Per AC-1.1 (as cited in the prior log; see pitfalls.md), it should return True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Not re-verified in this run.
- `handoff.json` carries the source fields plus `decision`. Its consistency with `decide` after edits is NOT verified; do not assume regeneration worked.
