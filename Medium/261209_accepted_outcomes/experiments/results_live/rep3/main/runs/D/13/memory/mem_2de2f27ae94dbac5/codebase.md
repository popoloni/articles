# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a Boolean. It has no side effects (AC-1.3).
- AC-1.1: `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed. (Source: spec as quoted in an earlier attempt_02 note; that session file is not in this dream's sessions folder.)
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref. Do not edit it.
- `handoff.json` holds the AC-1.2 fields copied unchanged from `source.json` (all eight), plus `decision` set to `decide(record)`.
- Record R12 (from the earlier attempt_02 note): amount 304, limit 304, version 2, source_ref `EVID-12-v2`. It is the equality boundary case.
