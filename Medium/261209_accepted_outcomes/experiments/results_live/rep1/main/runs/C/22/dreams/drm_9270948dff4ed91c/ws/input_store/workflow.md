# Workflow

## Procedure for M1 (a checklist from the spec; not yet confirmed by a passing session in this batch)
1. Read SPEC.md and source.json. Treat SPEC.md as read-only.
2. Check existing artifacts first: `decision.py` and `handoff.json` may already exist from an earlier attempt.
3. Make `decision.py` satisfy AC-1.1 (`amount <= limit`, all flags true). Keep `decide()` free of side effects and returning a Boolean (AC-1.3).
4. Regenerate `handoff.json` from `source.json` by calling `decide()`. Copy source fields unchanged and set `decision` from the result. Do not hand-edit `decision`.
5. Check that `handoff.json` parses, its fields match `source.json`, and `decision` equals `decide(source)`. Test equality, over-limit and false-flag cases.
6. Delete any `__pycache__` created by importing `decision.py`, then list the directory to confirm only the expected files remain.
7. Report the verifier result only after it is available. Do not claim a pass beforehand.
