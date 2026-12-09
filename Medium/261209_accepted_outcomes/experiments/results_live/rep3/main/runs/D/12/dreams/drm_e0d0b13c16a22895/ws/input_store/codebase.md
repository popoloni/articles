# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a bool.
- AC-1.1 (quoted in the prior-store notes, not re-read in this session): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref. Do not edit it.
- `handoff.json` holds the AC-1.2 fields copied from `source.json` (all eight, unchanged), plus `decision` set to `decide(record)`.
- The M1 spec file is not in the store; the AC text above is the only copy available.
