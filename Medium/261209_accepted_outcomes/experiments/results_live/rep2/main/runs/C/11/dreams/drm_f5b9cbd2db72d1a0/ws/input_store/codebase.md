# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`. Per AC-1.1 (as recorded in the prior store; the spec itself is not in this job's inputs), it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- The boundary fix (`<` changed to `<=`) is recorded as a verified correction in the prior store, citing a verifier 4/4 pass for attempt_02. That attempt's transcript is not in `sessions/`, so the fix is carried forward, not re-verified here. See open_questions.md.
- `handoff.json` holds the source fields plus a `decision` field, regenerated from `source.json` through `decide()`. Carried forward: for record R08 (amount 234, limit 236, version 2, source_ref EVID-08-v2), `decision` is true.
- `source.json` and `SPEC.md` are inputs; do not modify them.
