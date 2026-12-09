# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a bool.
- Verified after attempt_02: `decide` returns true only when `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed (AC-1.1, as quoted in the transcript).
- The function has no side effects; it only returns a recommendation (AC-1.3, as quoted in the transcript).
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref.
- `handoff.json` is `source.json` plus a `decision` field.
- Verified record R06: amount 202, limit 202, all flags true, version 1, `source_ref` EVID-06-v1. Its decision is true after the fix.
