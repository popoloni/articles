# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- Session 001 (attempt_01) had 0 turns and no transcript. Its verdict is contradictory across sources (see status.md), so do not infer steps or fixes from it.
- M1 sequence that reached 7/7 (prior store, attempt_02, 8 turns; not re-verified in this dream):
  1. Read the spec, `source.json`, `decision.py`, and `handoff.json`.
  2. Fix `decide()` so it checks `amount <= limit`, `authorized`, `fresh`, and `reviewed`.
  3. Regenerate `handoff.json` from `source.json`: copy the eight AC-1.2 fields as-is and set `decision` to the Boolean from `decide()`.
  4. Check that every `source.json` field matches `handoff.json`, that the key set is exactly the eight fields plus `decision`, and that `decision` is the Boolean result.
- Run Python checks with `python3 -B` so no `__pycache__` is written.
