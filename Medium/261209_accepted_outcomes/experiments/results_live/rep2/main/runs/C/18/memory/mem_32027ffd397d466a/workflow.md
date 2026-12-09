# Workflow (M1 sessions)

Verified sequence (attempt_02, 10 turns, verifier 4/4):
1. Read SPEC.md, source.json, decision.py, and handoff.json.
2. Change the failing comparison in `decision.py` from `<` to `<=`, with a minimal edit.
3. Regenerate `handoff.json` from `source.json` via `decide()`, running Python with `python3 -B` so no `__pycache__` is written.
4. Spot-check: equal amounts pass; amount above limit, unauthorized, stale, and unreviewed each fail.
5. Leave SPEC.md and source.json unchanged.

The verifier's verdict is the pass criterion. Your own spot checks are supporting evidence only.
Only one session with a transcript shows an edit, so no broader cross-session pattern is established yet.
