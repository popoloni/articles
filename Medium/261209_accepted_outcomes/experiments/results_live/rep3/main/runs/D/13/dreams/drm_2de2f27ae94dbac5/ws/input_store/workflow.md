# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- A session with 0 turns: keep only its header and verdict. Do not infer steps or fixes from it.
- M1 sequence that reached 7/7 (verified in attempt_02, 8 turns):
  1. Read the spec, `source.json`, `decision.py`, and `handoff.json`.
  2. Change the comparison in `decide()` from `<` to `<=` for amount vs limit; keep the authorized, fresh, and reviewed checks.
  3. Regenerate `handoff.json` from `source.json` with `decide()`: copy the eight AC-1.2 fields as-is and set `decision`.
  4. Check that every `source.json` field matches `handoff.json` and that `decision` is the Boolean result.
- Run Python checks with `python3 -B` so no `__pycache__` is written.
