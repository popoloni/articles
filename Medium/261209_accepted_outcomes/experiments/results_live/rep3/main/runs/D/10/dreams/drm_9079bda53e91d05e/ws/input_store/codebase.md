# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a bool.
- AC-1.1 (quoted in the attempt_02 transcript): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref.
- `handoff.json` holds the AC-1.2 fields copied from `source.json`, plus `decision` set to `decide(record)`.
- Starting state seen in attempt_02: `decide` already used `<=` but omitted the `reviewed` check. `handoff.json` had no `reviewed` field.
- Latest record seen (attempt_02): R09, amount 253, limit 253, all flags true, version 2, source_ref EVID-09-v2, decision true.
