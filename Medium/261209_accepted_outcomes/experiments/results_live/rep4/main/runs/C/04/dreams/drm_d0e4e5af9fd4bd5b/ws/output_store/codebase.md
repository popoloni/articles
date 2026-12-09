# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Per AC-1.1 (as stated in the prior log, see pitfalls.md), it should return True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- `handoff.json` carries the source fields plus `decision`. Its consistency with `decide` after edits is not verified in this run.
