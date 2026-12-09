# Codebase: M1 release-decision (verified)

- `decision.py` exposes `decide(record)`. Per SPEC AC-1.1 it returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified: the pre-fix code used `record['amount'] < record['limit']`, which failed the boundary check (see pitfalls.md). Attempt_02 changed it to `<=`; the verifier then passed 4/4.
- `handoff.json` = the fields of `source.json` plus a `decision` field computed by `decide(source)`.
- Example record (session 002, id R24): amount 508, limit 508, authorized/fresh/reviewed true, version 4, source_ref EVID-24-v4. Its decision is true after the fix; it was false before.
- `source.json` and `SPEC.md` are inputs. Attempt_02 left both unchanged.
