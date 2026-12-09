# Workflow (M1 sessions)

- Pattern from attempt_02 (verifier 4/4 passed, per prior store; transcript not in this run's sessions/):
  1. Read SPEC.md, source.json, decision.py, and handoff.json.
  2. Make the minimal edit to the failing comparison (`<` to `<=`).
  3. Regenerate handoff.json from source.json through `decide()`, using `python3 -B` so no `__pycache__` is written.
  4. Spot-check the boundary and the failing flags: equal amounts pass, amount above limit fails, unauthorized fails.
- Treat the verifier's verdict as the pass criterion. Your own spot checks are supporting evidence only.
