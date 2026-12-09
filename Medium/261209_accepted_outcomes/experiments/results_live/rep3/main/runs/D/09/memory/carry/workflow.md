# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- A session with 0 turns: keep only its header and verdict. Do not infer steps or fixes from it (attempt_01).
- M1 sequence that passed the verifier (attempt_02, 7/7): fix the comparison in `decision.py` to `<=`; regenerate `handoff.json` from `source.json` with `decision` set to `decide(record)`; check the output file; then rely on the verifier verdict.
- Run Python checks with `python3 -B` so no `__pycache__` is written (attempt_02 transcript; the earlier "exec" note was not supported).
