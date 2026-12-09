# Memory status

- Sources: `sessions/001-M1-attempt_01.md`, `sessions/002-M1-attempt_02.md` (milestone M1: decision function plus evidence handoff).
- Attempt_01: 0 turns, stop=seeded, no transcript. Session header verifier result: 6/7, with only M1.evidence_fidelity failing.
- Attempt_02: 10 turns, stop=success, verifier 7/7 passed. Fix: added `fresh` to `decide()` and regenerated the handoff from `source.json`. See `pitfalls.md` and `workflow.md`.
- Unresolved: the prior store recorded attempt_01 as 5/7 with M1.evidence_fields failing. The session file does not show that. Treat it as unconfirmed.
- Attempt_02's own report says the hidden verifier was not run in the workspace. The 7/7 comes from the verifier verdict recorded in the session file.
