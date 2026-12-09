# Codebase: M1 release-decision contract

Source: M1 section of SPEC.md, as quoted in session 002. SPEC.md is read-only.

## AC-1.1 (M1)
- `decision.py` exposes `decide(record)`.
- Returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.

## Handoff
- `handoff.json` holds the fields of source.json: id, amount, limit, authorized, fresh, reviewed, version, source_ref. Plus `"decision"`, the output of `decide()` on that record.
- Session 002 regenerated it from source.json: load record, set `decision = decide(record)`, dump JSON.

## Source record varies by attempt
- Session 002's current source.json was R04 (amount 167, limit 168, all flags true, version 1, source_ref EVID-04-v1). Read source.json each time; do not reuse example values from memory.
