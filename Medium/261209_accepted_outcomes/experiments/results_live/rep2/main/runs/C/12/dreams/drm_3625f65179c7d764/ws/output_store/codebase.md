# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`. Per AC-1.1 (quoted in the attempt_02 transcript from SPEC.md), it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified correction (attempt_02, verifier 4/4 passed): the original comparison was `amount < limit`. It was changed to `amount <= limit`. The other three checks were left unchanged.
- `handoff.json` holds the source fields from `source.json` plus a `decision` field, regenerated through `decide()`.
- Worked example from the attempt_02 transcript: record R12 (amount 304, limit 304, authorized/fresh/reviewed true, version 2, source_ref EVID-12-v2). Its `decision` was `false` before the fix and is `true` after it.
- `source.json` and `SPEC.md` are inputs and are not to be modified.
