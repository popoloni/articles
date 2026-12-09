# Milestone M1 (release-decision recommendation)

## Status (conflicts flagged, not resolved)
- attempt_01: the only session file (sessions/001-M1-attempt_01.md) shows 0 turns, stop=seeded, cost $0, and no transcript. Its header says "Verifier after this attempt: 4/4 passed". The existing store said 3/4 with FAIL M1.boundary. The file does not support either verdict cleanly; treat attempt_01 as having no usable procedural evidence.
- attempt_02: the store reports 11 turns, stop=success, verifier 4/4, with transcript sessions/002-M1-attempt_02.md. That transcript is NOT present in sessions/, so attempt_02 is unverified in this dream.

## Unverified report (attempt_02, not confirmed by a session file here)
- Reported root cause of M1.boundary: `decide()` in `decision.py` used `amount < limit`. Reported fix: `<=`. See pitfalls.md.
