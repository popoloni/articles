# Workflow

## Verified procedure (M1, attempt 02, verifier 4/4 passed)
1. Read SPEC.md and source.json. Keep SPEC.md read-only.
2. Read decision.py and handoff.json; check for a comparison that disagrees with AC-1.1 (for M1, `<` instead of `<=`).
3. Fix the comparison in decision.py. Keep the function returning a Boolean with no side effects.
4. Regenerate handoff.json from source.json: copy the source fields, add `decision = decide(record)`, and write the JSON.
5. Check that every source field equals the handoff value, the only extra key is `decision`, and `decision is True` for R24.
6. Remove any `__pycache__` created by importing decision.py.

## Notes
- A syntax error in a one-line check (`===`) was a typo in the check, not a deliverable failure; rerun the check after fixing it.
- Report verifier results only after they are available, and quote them exactly.
