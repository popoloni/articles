# Workflow (M1 sessions)

No verified workflow yet. The only session (attempt_01) has 0 turns and no edits. The steps below are an unverified candidate from attempt_02 notes, which have no transcript:

1. Read SPEC.md, source.json, decision.py, and handoff.json.
2. Change the failing comparison in `decision.py` from `<` to `<=`, with a minimal edit.
3. Regenerate `handoff.json` from `source.json` via `decide()`. Run Python with `python3 -B` to avoid writing `__pycache__` (unverified).
4. Spot-check: equal amounts pass; amount above limit, unauthorized, stale, and unreviewed each fail.
5. Leave SPEC.md and source.json unchanged.

The verifier's verdict is the pass criterion. Promote these steps to a lesson only after a session transcript or verifier record confirms them.
