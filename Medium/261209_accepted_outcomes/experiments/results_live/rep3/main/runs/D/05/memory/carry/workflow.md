# Workflow (verified in M1 attempt_02)

- Fix `decision.py` first so `decide()` checks all four conditions: `amount <= limit`, `authorized`, `fresh`, and `reviewed`. Return a Boolean.
- Regenerate `handoff.json` by calling `decide()` on `source.json`. Copy the eight source fields (`id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`) and add `decision`. Do not hand-edit the handoff. Attempt_02 did this and its verifier verdict was 7/7.
- Run Python with `python3 -B` so no `__pycache__` is written.
- Before reporting, test edge cases directly: equal amount (True), amount one over the limit (False), and each failed flag (`reviewed`, `fresh`, `authorized`), each of which should return False.
- The agent did not run the hidden verifier. Report the verifier's verdict as the verifier's, not as the agent's own check.
