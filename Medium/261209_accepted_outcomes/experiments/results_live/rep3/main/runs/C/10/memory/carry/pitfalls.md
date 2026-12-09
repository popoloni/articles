# Pitfalls

- Limit comparison: the spec (AC-1.1) allows equality. Use `amount <= limit`, not `<`. Equality must pass when all other conditions hold.
- Hand-typed evidence drifts. Where possible, generate `handoff.json` from `source.json` by copying the record and adding `decision = decide(record)`, rather than retyping fields. (Recorded in the store for attempt_02; no session file confirms it.)
- Leftover artifacts: importing `decision.py` from the workspace can create `__pycache__`. Run Python with `-B` from the scratchpad, or remove `__pycache__` before finishing.
- Keep scratch scripts and test runs out of the workspace.
- Do not edit `SPEC.md` or `source.json`.
- Verify verdicts against session files before trusting them. The store has contradicted itself on attempt_01 (4/4 in the session file vs. 3/4 in an earlier store entry) and on attempt_02 turn count; check the session file first.
