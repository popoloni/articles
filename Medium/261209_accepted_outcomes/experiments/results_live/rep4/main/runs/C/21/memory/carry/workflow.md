# Workflow (M1)

- Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` from the workspace before editing. Read `source.json` fresh each run; its values differ between runs.
- Verifier verdicts come from session files only. Report a verdict as pending unless a session file states it.
- Session history (sessions/ holds 2 sessions):
  - attempt_01: executor 0 turns, stop=seeded, cost $0.000. Verifier 3/4 passed; FAIL M1.boundary.
  - attempt_02: executor 10 turns, stop=success. Verifier 4/4 passed. Fixed `<` to `<=` in `decide()` and regenerated `handoff.json` through `decide()`.
- Pattern: the verifier checks the boundary case (`amount == limit`). Test it explicitly before reporting M1 complete.
