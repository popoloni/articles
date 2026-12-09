# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- Steps that passed in attempt_02 (verifier 7/7):
  1. Read SPEC.md, `source.json`, `decision.py`, and `handoff.json`.
  2. Fix `decide()` so it uses `amount <= limit` and keeps `authorized`, `fresh`, `reviewed`.
  3. Regenerate `handoff.json` from `source.json` with a one-off `python3 -B -c` command: copy the eight AC-1.2 fields unchanged and set `decision` from `decide()`. No helper file was written into the workspace.
  4. Re-read `handoff.json` and check that the eight fields match `source.json` and `decision` is the Boolean from `decide(source)`.
- Run Python with `python3 -B` so no `__pycache__` is written.
- Keep the workspace to the four files above.
