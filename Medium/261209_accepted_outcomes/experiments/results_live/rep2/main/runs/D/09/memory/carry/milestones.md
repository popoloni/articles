# Milestone status: M1 (release-decision recommendation)

- Current verified state: M1 passes 7/7. Verified by attempt_02 (executor 8 turns, stop=success, verifier 7/7). The attempt_02 transcript is present in this dream's sessions/.
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed.
- Attempt_01: verifier 6/7, failing M1.boundary ("amount == limit must be allowed"). The executor ran 0 turns with stop=seeded, so no work was done. It is not a pass. An earlier note saying it passed 7/7 was wrong; the session file records 6/7.
- Attempt_02 starting state: `decision.py` used strict `<`, and `handoff.json` read `"decision": true`.
