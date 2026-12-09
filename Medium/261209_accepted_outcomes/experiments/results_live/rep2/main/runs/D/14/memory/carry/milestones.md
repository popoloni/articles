# Milestone status: M1 (release-decision recommendation)

- Spec AC-1.1 (from the store; the spec itself is not in this workspace): `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed; all four conditions are required.
- Verified in sessions/: only attempt_01 is present. It shows 0 turns, stop=seeded, no work done, and no transcript body. This is NOT evidence that M1 passes.
- Conflict: the verdict for attempt_01 is recorded as 7/7 in sessions/001-M1-attempt_01.md but as 6/7 (failing M1.boundary) in the earlier store note. The session file is the primary record, but a 0-turn run should not score a pass. Treat the attempt_01 verdict as unresolved.
- Attempt_02 is referenced by the store (10 turns, verifier 7/7, boundary fix) but its transcript (002-M1-attempt_02.md) is not in sessions/. Its claims are unverified here.
- Current M1 status: NOT confirmed passing. Re-verify with the verifier before relying on it.
