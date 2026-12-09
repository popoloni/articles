# Codebase: M1 release-decision (verified from transcripts)

- `decision.py` exposes `decide(record)`. Per AC-1.1 (spec), it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Seeded bug (attempt_01, verifier 3/4, FAIL M1.boundary): the comparison was `amount < limit`, which rejects amount == limit.
- Fix (attempt_02, verifier 4/4 passed): changed only the comparison to `<=`. The other three checks were unchanged.
- Spot checks run in attempt_02 after the fix: equal amount with other conditions true gives True; limit+1 gives False; authorized=False gives False.
- `handoff.json` holds the source fields plus a `decision` field. For record R08 (amount 234, limit 236, version 2, source_ref EVID-08-v2), `decision` is true.
- `source.json` and `SPEC.md` are inputs. Attempt_02 left both unchanged.
