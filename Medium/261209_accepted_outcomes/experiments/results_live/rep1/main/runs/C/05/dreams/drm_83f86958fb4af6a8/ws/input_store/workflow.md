# Workflow (verified only)

- Read SPEC.md and source.json first. Treat the spec as read-only.
- Inspect the code (for example `decision.py`) and `handoff.json` before editing.
- Fix the bug in the code, then regenerate `handoff.json` from `source.json` with the decision function, so values are not hand-copied.
- Verify with inline assertions covering the boundary (amount == limit), the just-above-boundary case (limit + 1), and each required flag (for example fresh=False).
- Sessions without a transcript (such as attempt_01's 0-turn run) give no usable lessons. Do not promote their claims.
