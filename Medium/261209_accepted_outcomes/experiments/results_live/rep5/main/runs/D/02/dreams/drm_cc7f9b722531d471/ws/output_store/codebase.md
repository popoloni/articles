# Codebase: M1 release-decision contract

Source: the M1 section of SPEC.md, as quoted in session 002. Treat SPEC.md as read-only.

## AC-1.1 (M1)
- `decision.py` exposes `decide(record)`.
- It returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.

## Handoff
- `handoff.json` holds the source record fields: id, amount, limit, authorized, fresh, reviewed, version, source_ref.
- It also holds `"decision"`, the output of `decide()` on that record.
- Session 002 regenerated it from `source.json` after the fix. The example record was id R02, amount 132, limit 134, all flags true, version 1, source_ref EVID-02-v1, decision true. Verifier result: 7/7.
