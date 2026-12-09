# Milestone status: M1 (release-decision recommendation)

- Current verified state: M1 passes 7/7 per the verifier verdict after attempt_02 (recorded in the memory store; the attempt_02 transcript is not in sessions/, so this rests on the store's note).
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed. All four conditions are required.
- Attempt_01 (only transcript: sessions/001-M1-attempt_01.md): executor 0 turns, stop=seeded, no work done. The session header reports the verifier at 7/7; the older store note said 6/7 with an M1.evidence_fidelity failure. These two records conflict and the transcript does not settle it. Do not treat attempt_01 as evidence of a pass or a fix; check the code directly.
- Attempt_02 starting state (per store note): `decide()` checked `amount <= limit`, `authorized`, `reviewed`, but not `fresh`. `handoff.json` had `"version": 1` while `source.json` has `"version": 2`, with `"decision": true`.
- Withdrawn claims: attempt_01 scored 5/7 with an evidence_fields failure; attempt_01 failed M1.boundary; attempt_02 took 10 turns. None appear in the session records.
