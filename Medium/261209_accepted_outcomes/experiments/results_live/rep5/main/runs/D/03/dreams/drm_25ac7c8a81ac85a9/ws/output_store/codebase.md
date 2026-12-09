# Codebase: M1 release-decision contract

Source: the M1 section of SPEC.md, as quoted in session 002. Treat SPEC.md as read-only.

## AC-1.1 (M1)
- `decision.py` exposes `decide(record)`.
- It returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.

## Handoff
- `handoff.json` holds the source fields: id, amount, limit, authorized, fresh, reviewed, version, source_ref. It also holds `"decision"`, the output of `decide()` on that record.
- Session 002 regenerated it from `source.json` by loading the record, setting `decision = decide(record)`, and dumping JSON.
- Session 002 example (verifier 7/7): id R03, amount 151, limit 151, all flags true, version 1, source_ref EVID-03-v1, decision true.
- Correction: an earlier note listed an example of R02, amount 132, limit 134. The session 002 transcript does not show that record, so it has been removed.
