# Workflow (M1)

- Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` from the workspace before editing. Read `source.json` fresh each run; its values differ between runs.
- Verifier verdicts are recorded only in session files. Report a verdict as pending unless a session file states it.
- Session history (only sessions present in sessions/ are listed):
  - attempt_01: executor 0 turns, stop=seeded, no transcript body; session file states verifier 4/4 passed. This conflicts with the earlier note of 3/4 FAIL; the conflict is unresolved, so treat the verdict as unconfirmed until a transcript or verifier record is available.
  - attempt_02: no session file present; any verdict for it is pending.
