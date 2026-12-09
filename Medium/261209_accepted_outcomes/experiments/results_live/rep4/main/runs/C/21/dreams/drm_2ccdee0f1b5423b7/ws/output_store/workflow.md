# Workflow (M1)

- Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` from the workspace before editing. Read `source.json` fresh each run; its values differ between runs.
- Verifier verdicts come from session files only. Report a verdict as pending unless a session file states it.
- Session history (sessions/ holds 1 session):
  - attempt_01 (001-M1-attempt_01.md): executor 0 turns, stop=seeded, cost $0.000. Header states verifier 4/4 passed. No transcript body, so no edits are recorded.
- Conflict: earlier notes cite an attempt_02 (4/4 pass) and an attempt_01 3/4 FAIL on M1.boundary. Neither appears in the sessions available here. Resolve against the sessions before acting on them.
- Pattern to test rather than assume: the boundary case (`amount == limit`) is the one earlier notes say the verifier checks.
