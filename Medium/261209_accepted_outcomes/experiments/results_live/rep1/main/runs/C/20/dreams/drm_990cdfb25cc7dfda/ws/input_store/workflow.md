# Workflow

## Procedure for M1 (carried from the prior store; the verifying session is not present here)
1. Read SPEC.md and source.json. Treat SPEC.md as read-only.
2. Check existing artifacts first: `decision.py` and `handoff.json` may already exist from an earlier attempt.
3. Make the comparison in `decision.py` `amount <= limit` per AC-1.1 (see pitfalls.md for the status of this fix). Keep `decide()` free of side effects and returning a Boolean.
4. Regenerate `handoff.json` from `source.json` by calling `decide()`. Copy the record fields unchanged and set `decision` from the result.
5. Check that `handoff.json` parses and its fields match `source.json`.
6. Report what changed. Hidden tests were not run in any session here, so do not claim they passed.
