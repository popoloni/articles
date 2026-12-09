# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- M1 sequence that passed the verifier 7/7 (attempt_02, 10 turns):
  1. Read the spec, `source.json`, `decision.py`, and `handoff.json`.
  2. Make sure `decide()` requires `amount <= limit`, `authorized`, `fresh`, and `reviewed`.
  3. Regenerate `handoff.json` from `source.json` with a one-off `python3 -B` script: copy the eight AC-1.2 fields unchanged and set `decision` to the Boolean from `decide()`.
  4. Check that the key set is exactly the eight fields plus `decision`, that every field matches `source.json`, and that `decision` is the Boolean result of `decide(source)`.
- Run Python with `python3 -B` so no `__pycache__` is written.
- Writing a helper script into the workspace was denied by a permission prompt. Keep the workspace to SPEC.md, source.json, decision.py, and handoff.json, and remove any helper script after use.
