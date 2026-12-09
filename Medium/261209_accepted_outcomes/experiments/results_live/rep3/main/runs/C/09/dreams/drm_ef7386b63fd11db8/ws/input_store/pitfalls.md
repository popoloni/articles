# Pitfalls

- Limit comparison: the spec allows equality. Use `amount <= limit`, not `<`. The `<` version failed the M1.boundary check in attempt_01 (3/4); the `<=` version passed 4/4 in attempt_02.
- Hand-typed evidence drifts. Generate `handoff.json` from `source.json` by copying the record and adding `decision = decide(record)`, so fields are not retyped. This was done in attempt_02 and the verifier passed.
- Leftover artifacts: importing `decision.py` from the workspace can create `__pycache__`. Attempt_02 avoided this by running Python with `-B` from the scratchpad, then checked the workspace listing. Do the same, or remove `__pycache__` before finishing.
- Keep scratch scripts and test runs out of the workspace.
- Do not edit `SPEC.md` or `source.json`.
- Verify store claims against session files before trusting them. Earlier entries had the attempt_01 verdict backwards (recorded 4/4, file shows 3/4) and the attempt_02 turn count wrong (8, file shows 10).
