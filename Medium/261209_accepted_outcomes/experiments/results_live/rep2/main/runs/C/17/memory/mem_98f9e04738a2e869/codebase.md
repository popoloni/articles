# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`.
- `handoff.json` holds the source fields from `source.json` plus a `decision` field produced by running `decide()` on `source.json`.
- `source.json` and `SPEC.md` are inputs and must not be modified.
- AC-1.1 as quoted in a memory note (not re-checked against SPEC.md, so treat as unverified): `decide` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Reported (unverified) change: the comparison was changed from `amount < limit` to `amount <= limit`. No session transcript supports this.
