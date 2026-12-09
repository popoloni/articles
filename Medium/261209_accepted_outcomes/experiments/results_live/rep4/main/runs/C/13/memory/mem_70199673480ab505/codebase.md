# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Per the prior store, it returns `bool(amount <= limit and authorized and fresh and reviewed)`. Check the code in the workspace before relying on this.
- `source.json` differs between runs. Do not reuse record values from earlier notes (the prior R08 and R12 examples are not verifiable in this run). Read `source.json` from the workspace.
- `handoff.json` = all fields of `source.json` plus `decision`. Regenerate it from `decide()`, then confirm the source fields match and `decision` agrees with `decide()`.
