# Codebase (M1 workspace)

- Spec M1 (AC-1.1, as quoted in session 002): `decision.py` exposes `decide(record)`, which returns Boolean true only if `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.3: `decide` has no side effects.
- `source.json` holds the evidence record (id, amount, limit, authorized, fresh, reviewed, version, source_ref). Do not edit it.
- `handoff.json` holds the eight AC-1.2 fields copied unchanged from `source.json`, plus `decision` set to `decide(record)`.
- Record R14 at session 002 time: amount 336, limit 338, authorized/fresh/reviewed true, version 3, source_ref `EVID-14-v3`. Its decision is true. The record may have changed since, so re-read `source.json`.
