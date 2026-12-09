# Workflow (verified in M1 attempt_02)

- Fix the function first, then regenerate `handoff.json` by calling `decide()` on the source record. Do not hand-edit the handoff file. Attempt_02 used this and passed 7/7.
- Handoff fields: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`, plus `decision`.
- After running Python that imports `decision.py`, delete the generated `__pycache__` directory so only deliverables remain.
- Test the edge cases directly (equal amount, amount over limit, failed flag) before reporting.
