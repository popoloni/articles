# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a bool.
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref.
- `handoff.json` is `source.json` plus a `decision` field.
- Reported, unverified here (from the missing attempt_02 transcript): `decide` returns true only when `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true (AC-1.1 excerpt). It has no side effects (AC-1.3 excerpt).
- Reported, unverified here: record R06 (amount 202, limit 202, all flags true, version 1, source_ref EVID-06-v1) gives decision true after the fix.
