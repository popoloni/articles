# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`. Per AC-1.1 (spec), it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified correction (verifier 4/4 passed, per the attempt_02 record carried in this store): the boundary comparison must be `<=`. The other three checks were unchanged.
- Spot checks after the fix: equal amount with other conditions true gives True; limit+1 gives False; authorized=False gives False.
- `handoff.json` holds the source fields plus a `decision` field, regenerated from `source.json` through `decide()`. For record R08 (amount 234, limit 236, version 2, source_ref EVID-08-v2), `decision` is true.
- `source.json` and `SPEC.md` are inputs; do not modify them.
