# Workflow (M1)

- Pattern across both sessions: the first attempt failed the boundary check; the second attempt passed after fixing it. Start by checking the boundary case (`amount == limit`).
- Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` from the workspace before editing. Read `source.json` fresh each run; its values differ between runs.
- Verifier verdicts are recorded only in session files. Report a verdict as pending unless a session file states it.
- Session history:
  - attempt_01: executor 0 turns, stop=seeded; verifier 3/4 (FAIL M1.boundary).
  - attempt_02: executor 10 turns, stop=success; verifier 4/4 (passed after the `<=` fix and handoff regeneration).
- attempt_02 also removed a `__pycache__` directory left by its import. The verifier did not flag this; it is not a verified requirement.
