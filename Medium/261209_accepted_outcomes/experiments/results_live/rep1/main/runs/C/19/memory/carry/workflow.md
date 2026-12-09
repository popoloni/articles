# Workflow

## Verified procedure for M1 (from attempt_02, verifier 4/4 pass)
1. Read SPEC.md and source.json. Treat SPEC.md as read-only.
2. Check existing artifacts first: `decision.py` and `handoff.json` may already exist from an earlier attempt.
3. Fix the comparison in `decision.py` to `amount <= limit`. Keep `decide()` free of side effects and returning a Boolean.
4. Regenerate `handoff.json` from `source.json` by calling `decide()`. Copy the record fields unchanged and set `decision` from the result.
5. Check that `handoff.json` parses and its fields match `source.json`.
6. Report what changed. Hidden tests were not run in the verified session, so do not claim they passed.
