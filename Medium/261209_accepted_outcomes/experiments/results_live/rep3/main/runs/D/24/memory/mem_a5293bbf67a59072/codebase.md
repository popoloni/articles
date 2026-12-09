# Codebase (M1 workspace)

- SPEC.md (in the workspace) M1:
  - AC-1.1: `decision.py` exposes `decide(record)`, returning true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
  - AC-1.2: `handoff.json` holds the eight fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) copied unchanged from `source.json`, plus `decision` set to the Boolean `decide(record)`.
  - AC-1.3: `decide` has no side effects.
- `source.json` is the evidence record. Do not edit it.
- Workspace files: SPEC.md, source.json, decision.py, handoff.json.
- Observed in attempt_02: the original `decision.py` checked `amount < limit` and the other three flags. The fix changed only the comparison to `<=`.
- Record values are not stored here. Re-read `source.json`.
