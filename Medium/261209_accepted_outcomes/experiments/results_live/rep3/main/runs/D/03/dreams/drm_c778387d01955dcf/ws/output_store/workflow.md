# Workflow (verified in M1 attempt_02)

- Fix `decision.py` first so `decide()` checks all four conditions (`amount <= limit`, `authorized`, `fresh`, `reviewed`).
- Regenerate `handoff.json` by calling `decide()` on `source.json`, then write the source fields plus `decision`. Do not hand-edit the handoff. Attempt_02 did this and passed 7/7.
- Handoff fields: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`, `decision`.
- Run Python with `python3 -B` so no `__pycache__` is written. Attempt_02 did this. (The earlier note about deleting `__pycache__` afterward is not in any transcript.)
- Test edge cases directly before reporting: equal amount, amount over limit, and each failed flag (`reviewed`, `fresh`).
- The hidden verifier was not run by the agent. Report the verifier result as the verifier's verdict, not as the agent's own check.
