# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a bool.
- Spec AC-1.1 (quoted in the attempt_02 transcript): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref.
- `handoff.json` is `source.json` plus a `decision` field.
- Verified fix (attempt_02, verifier 7/7): the amount check was `amount < limit`; it is now `amount <= limit`.
- Latest record seen (attempt_02): R08, amount 234, limit 236, all flags true, version 2, source_ref EVID-08-v2, decision true.
