# Workflow (M1 sessions)

Sequence reported for attempt_02 (10 turns, verifier 4/4). No transcript for it is in sessions/, so this is carried forward from prior notes and is not verified:
1. Read SPEC.md, source.json, decision.py, and handoff.json.
2. Change the failing comparison in `decision.py` from `<` to `<=`, with a minimal edit.
3. Regenerate `handoff.json` from `source.json` via `decide()`. Running Python with `python3 -B` avoids writing `__pycache__`.
4. Spot-check: equal amounts pass; amount above limit, unauthorized, stale, and unreviewed each fail.
5. Leave SPEC.md and source.json unchanged.

The verifier's verdict is the pass criterion. Your own spot checks are supporting evidence only.
Evidence base is thin: one session file with no transcript body, so no cross-session pattern is established.
