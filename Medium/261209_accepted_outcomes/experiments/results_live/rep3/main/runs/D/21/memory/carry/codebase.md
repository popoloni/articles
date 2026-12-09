# Codebase (M1 workspace)

- Spec M1, AC-1.1: `decision.py` exposes `decide(record)`, which returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- AC-1.3: `decide` has no side effects.
- AC-1.2: `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) copied unchanged from `source.json`, plus `decision` set to the Boolean `decide(record)`.
- `source.json` is the evidence record. Do not edit it.
- Current `decision.py` (after attempt_02): `return bool(record['amount'] <= record['limit'] and record['authorized'] and record['fresh'] and record['reviewed'])`.
- Latest record: R20 (see status.md). Always re-read `source.json` rather than trusting stored values.
