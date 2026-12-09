# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. After the attempt_02 fix it returns `bool(amount <= limit and authorized and fresh and reviewed)`. Before the fix it used `<` (see pitfalls.md). Check the workspace file before relying on this.
- `handoff.json` = the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`.
- `source.json` differs between runs. Do not reuse record values from earlier notes. Read it from the workspace.
- Last observed record (attempt_02 only): id R14, amount 336, limit 338, all flags true, version 3, source_ref EVID-14-v3. Its decision is true.
- Earlier R08/R12 examples are not in any session here and are dropped.
