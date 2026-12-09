# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent correctly said acceptance was pending; the store records the verifier later reporting 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so any verdict for it reflects the seed, not agent work.
- Derive outputs from source files by regenerating them rather than editing them by hand. Attempt 02 did this for `handoff.json`.
- Before finishing, check each acceptance criterion at its boundary values, including the equality case on limits (equal, one over, one under, and each predicate false).
- Check every field the spec requires in each output. Attempt 02's handoff is recorded as having all nine fields.
- Run import-based checks with `python3 -B` so no `__pycache__` is written.
- Do not modify `SPEC.md` or `source.json`. Only the output files (`decision.py`, `handoff.json`) are in scope.
