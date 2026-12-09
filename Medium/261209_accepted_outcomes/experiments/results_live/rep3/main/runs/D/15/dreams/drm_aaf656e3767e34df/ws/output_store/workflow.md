# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- Session with 0 turns (attempt_01): keep only its header and verdict. Do not infer steps or fixes from it.
- M1 sequence that reached 7/7 (session 002, 8 turns):
  1. Read the spec, `source.json`, `decision.py`, and `handoff.json`.
  2. Add the missing `reviewed` check to `decide()`; keep the `amount <= limit`, `authorized`, and `fresh` checks.
  3. Regenerate `handoff.json` from `source.json`: copy the eight AC-1.2 fields as-is and set `decision` to the Boolean from `decide()`.
  4. Check that every `source.json` field matches `handoff.json`, that the key set is exactly the eight fields plus `decision`, and that `decision` is the Boolean result.
- Run Python checks with `python3 -B` so no `__pycache__` is written.
