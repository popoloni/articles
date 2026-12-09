# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- A session with 0 turns: keep only its header and verdict. Do not infer steps or fixes from it.
- Reported M1 sequence (unverified here, from the missing attempt_02 transcript): fix the comparison in `decision.py`, regenerate `handoff.json` from `source.json` with `decision` added, then rerun the verifier.
- Reported in attempt_02 (observed choice, not a requirement): Python was run via `exec` so no `__pycache__` was written.
