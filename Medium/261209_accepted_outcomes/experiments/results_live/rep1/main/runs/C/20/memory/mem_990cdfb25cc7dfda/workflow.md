# Workflow

## Procedure for M1 (the sequence that passed the verifier 4/4 in session 002)
1. Read SPEC.md and source.json. Treat SPEC.md as read-only.
2. Check existing artifacts first: `decision.py` and `handoff.json` may already exist from an earlier attempt.
3. Set the comparison in `decision.py` to `amount <= limit` (AC-1.1). Keep `decide()` free of side effects and returning a Boolean.
4. Regenerate `handoff.json` from `source.json` by calling `decide()`. Copy the source fields unchanged and set `decision` from the result. Do not hand-edit `decision`.
5. Check that `handoff.json` parses, its fields match `source.json`, and `decision` is `decide(source)`. Test equality, over-limit and false-flag cases.
6. Delete any `__pycache__` created by importing `decision.py`, then list the directory to confirm only the expected files remain.
7. Report the verifier result only after it is available. The agent in session 002 said it had not seen the hidden tests and did not claim a pass beforehand.
