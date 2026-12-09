# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed. (Spec wording as quoted in the sessions; the spec file is not in this workspace.)
- Status: PASSING per verifier in attempt_02 (10 turns, stop=success, verifier 7/7). Source: sessions/002-M1-attempt_02.md.
- attempt_01: 0 turns, stop=seeded, no work done. Verifier 6/7, FAIL M1.boundary ("amount == limit must be allowed"). The earlier store note recording this run as 7/7 is contradicted by the session file and is replaced.
- Single-session evidence only: one passing attempt (02). Re-run the verifier if the code changes.
