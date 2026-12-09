# Workflow (M1 sessions)

Sequence from attempt_02 (10 turns, verifier 4/4; transcript is in `sessions/002-M1-attempt_02.md`):
1. Read SPEC.md, source.json, decision.py, handoff.json, and list the directory.
2. Change the failing comparison in `decision.py` from `<` to `<=` with a minimal single-line Edit.
3. Regenerate `handoff.json` from `source.json` via `decide()`, running Python with `python3 -B` so no `__pycache__` is written.
4. Spot-check: `amount == limit` passes; amount above limit, unauthorized, stale, and unreviewed each fail.
5. Leave SPEC.md and source.json unchanged.

The verifier's verdict is the pass criterion. Your own spot checks are supporting evidence only.
Evidence base is still thin: two attempts on M1 only, one with a full transcript and one with 0 turns.
