# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- A session with 0 turns: keep only its header and verdict. Do not infer steps or fixes from it.
- Suggested M1 sequence (from prior-store notes; the attempt_02 transcript it came from is not in sessions/, so this is unverified):
  1. Read the spec, `source.json`, `decision.py`, and `handoff.json`.
  2. Make `decide()` check `amount <= limit` and `authorized`, `fresh`, and `reviewed`.
  3. Regenerate `handoff.json` from `source.json`: copy the AC-1.2 fields as-is and set `decision` to `decide(record)`.
  4. Read the output file back to check it.
  5. Rely on the verifier verdict.
- Run Python checks with `python3 -B` so no `__pycache__` is written.
