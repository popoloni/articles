# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`. Per AC-1.1 (as quoted in the prior store from the attempt_02 transcript), it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality passes.
- Verified correction (attempt_02, verifier 4/4 passed, per prior store): the comparison changed from `amount < limit` to `amount <= limit`. The other three checks were unchanged.
- `handoff.json` holds the source fields from `source.json` plus a `decision` field, regenerated through `decide()`.
- `source.json` and `SPEC.md` are inputs and must not be modified.
- Provenance: the attempt_02 transcript is not in this run's sessions/ directory, so the `<=` fix and the R12 example (amount 304, limit 304, all flags true; decision false before the fix, true after) are carried forward from the prior store and were not re-checked this run.
