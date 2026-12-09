# Milestone status: M1 (release-decision recommendation)

- Current verified state: M1 passes 7/7. Verified by the verifier after attempt_02 (executor 8 turns, 10 s, stop=success, cost $0.003). Source: sessions/002-M1-attempt_02.md.
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed. All four conditions are required.
- Attempt_01: executor 0 turns (stop=seeded, no work done). Verifier 6/7; the only failure was M1.evidence_fidelity (stale or missing evidence; preserve the current source record exactly). Not a pass.
- Superseded notes: the claims that attempt_01 scored 5/7 with an evidence_fields failure, that attempt_01 failed M1.boundary, and that attempt_02 took 10 turns are not in the session records and are withdrawn.
- Attempt_02 starting state: `decide()` checked `amount <= limit`, `authorized`, and `reviewed`, but not `fresh`. `handoff.json` had `"version": 1` while `source.json` has `"version": 2` (stale evidence), with `"decision": true`.
