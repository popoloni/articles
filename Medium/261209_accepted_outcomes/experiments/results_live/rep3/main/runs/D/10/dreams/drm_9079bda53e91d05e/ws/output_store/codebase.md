# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a bool.
- AC-1.1 (quoted in the attempt_02 transcript): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref. Do not edit it.
- `handoff.json` holds the AC-1.2 fields copied from `source.json` (all eight, unchanged), plus `decision` set to `decide(record)`.
- Starting state seen in attempt_02 (transcript read of `decision.py`): `decide` used `<=` and checked `authorized` and `reviewed`, but omitted `fresh`. `handoff.json` had `version` 1 where the source had 2, and no `fresh` field.
- Latest record seen (attempt_02): R10, amount 269, limit 270, all flags true, version 2, source_ref EVID-10-v2, decision true.
