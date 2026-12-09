# Pitfalls

- Limit comparison: the spec (AC-1.1) allows equality. Use `amount <= limit`, not `<`. Equality must pass when all other conditions hold.
- Do not edit `SPEC.md` or `source.json`.
- Verify verdicts against session files before trusting them. The store has contradicted itself on attempt_01 (4/4 in the session file vs. 3/4 in an earlier store entry) and on attempt_02 turn count. Check the session file first.
- A passing verifier verdict on a run with 0 turns and no transcript does not confirm that the milestone was built.
- Dropped as unverified (no session evidence): `__pycache__` cleanup advice, scratch-script placement advice, and handoff-generation script. Re-add only if a session confirms them.
