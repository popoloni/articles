# Workflow

- Record a session's verifier verdict as the verifier's result, not as the agent's own check.
- When a session has no transcript (0 turns), keep only its header and verdict. Do not infer steps or fixes from it.
- Verified sequence in M1: the verifier failed `M1.boundary` (attempt_01, 6/7). attempt_02 fixed the comparison in `decision.py`, regenerated `handoff.json` from `source.json` with `decision` added, and the verifier passed 7/7.
- Observed in attempt_02: Python was run with `exec` so no `__pycache__` was written. This is an observed choice, not a verified requirement.
