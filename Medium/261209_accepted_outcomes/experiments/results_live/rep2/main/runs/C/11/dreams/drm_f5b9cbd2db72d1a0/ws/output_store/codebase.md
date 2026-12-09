# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`. Per AC-1.1 (as recorded in the prior store; the spec is not in this job's inputs), it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality passes.
- Verified correction: the comparison was changed from `<` to `<=`. Reported as verifier 4/4 for attempt_02. No attempt_02 transcript is in `sessions/`, so this is carried forward, not re-checked here.
- `handoff.json` holds the source fields plus a `decision` field, regenerated from `source.json` through `decide()`. Carried forward: record R08 (amount 234, limit 236, version 2, source_ref EVID-08-v2) has `decision` true, consistent with the rule above.
- `source.json` and `SPEC.md` are inputs; do not modify them.
