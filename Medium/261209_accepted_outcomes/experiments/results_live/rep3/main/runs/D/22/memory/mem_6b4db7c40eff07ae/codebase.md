# Codebase (M1 workspace)

- Spec M1 (SPEC.md in the workspace):
  - AC-1.1: `decision.py` exposes `decide(record)`, returning Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
  - AC-1.2: `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) copied unchanged from `source.json`, plus `decision` set to the Boolean `decide(record)`.
  - AC-1.3: `decide` has no side effects.
- `source.json` is the evidence record. Do not edit it.
- `decision.py` after attempt_02 (verified 7/7): `return bool(record['amount'] <= record['limit'] and record['authorized'] and record['fresh'] and record['reviewed'])`.
- Before attempt_02, `decision.py` omitted `fresh` (the transcript shows `reviewed` was already present), and `handoff.json` had a stale `version` (3 instead of 4).
- Latest record: R22 (see status.md). Always re-read `source.json` rather than trusting stored values.
