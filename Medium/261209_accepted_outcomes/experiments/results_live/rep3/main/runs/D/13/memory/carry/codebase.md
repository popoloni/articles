# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a Boolean. It has no side effects (AC-1.3).
- AC-1.1 (read from the spec in attempt_02): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref. Do not edit it.
- `handoff.json` holds the AC-1.2 fields copied unchanged from `source.json` (all eight), plus `decision` set to `decide(record)`.
- Record R12 (seen in attempt_02): amount 304, limit 304, version 2, source_ref `EVID-12-v2`. It is the equality boundary case.
