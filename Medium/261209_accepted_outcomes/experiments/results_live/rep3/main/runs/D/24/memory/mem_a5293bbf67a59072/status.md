# Memory status (M1)

- Sessions on disk: `001-M1-attempt_01` and `002-M1-attempt_02`. Both transcripts are present.
- attempt_01: verifier 6/7. FAIL M1.boundary: `amount == limit` must be allowed. Executor stop=seeded, 0 turns. Its transcript is shortened and has no tool calls.
  - Supersedes the older memory claim of "7/7" and "FAIL M1.evidence_fidelity". The session header shows neither.
- attempt_02: verifier 7/7 passed (independent verifier). Executor stop=success, 9 turns. The transcript shows `decision.py` changed from `amount < limit` to `amount <= limit`, and `handoff.json` regenerated from `source.json`.
- Current state (per attempt_02): M1 passes. Re-read `source.json` and `decision.py` before relying on this, since the record may have changed.
