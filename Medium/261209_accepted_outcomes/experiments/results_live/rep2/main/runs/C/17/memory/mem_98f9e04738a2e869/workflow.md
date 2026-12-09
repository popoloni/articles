# Workflow (M1 sessions)

- Only verified corrections are kept as lessons. None are verified yet: the one session file (attempt_01) has 0 turns and no edit.
- Unverified candidate sequence (from an attempt_02 memory note, no session file):
  1. Read SPEC.md, source.json, decision.py, and handoff.json.
  2. Make the minimal edit to the failing comparison (`<` to `<=`).
  3. Regenerate handoff.json from source.json through `decide()`, using `python3 -B` so no `__pycache__` is written.
  4. Spot-check: equal amounts pass; amount above limit, unauthorized, stale, and unreviewed each fail.
- The verifier's verdict is the pass criterion. Your own spot checks are supporting evidence only.
- No cross-session pattern can be drawn yet.
