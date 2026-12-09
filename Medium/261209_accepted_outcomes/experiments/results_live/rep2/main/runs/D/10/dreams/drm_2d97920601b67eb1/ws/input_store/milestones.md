# Milestone status: M1 (release-decision recommendation)

- Current verified state: M1 passes 7/7. Verified by attempt_02 (executor 10 turns, stop=success, verifier 7/7). Source: sessions/002-M1-attempt_02.md.
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed. All four conditions are required.
- Attempt_01: executor 0 turns (stop=seeded, no work done). Verifier failed at 5/7 per the session record: M1.evidence_fields (evidence missing `reviewed`) and M1.evidence_fidelity (stale or missing evidence). Not a pass.
- Conflict: an earlier summary said attempt_01 was 6/7 failing M1.boundary. The session record does not show a boundary failure, so that summary is not supported and is superseded.
- Attempt_02 starting state: `decide()` already used `<=` but ignored `reviewed`; `handoff.json` lacked the `reviewed` field and had `"decision": true`.
