# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent correctly said acceptance was pending; the verifier later reported 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its 6/7 verdict reflects the seed, not agent work.
- Derive outputs from source files by regenerating them rather than editing them by hand. Attempt 02 did this for `handoff.json`.
- Before finishing, check each acceptance criterion at its boundary values, including the equality case on limits (equal, one over, one under, and each predicate false). Attempt 02 ran these checks.
- Check every field the spec requires in each output. Attempt 02's handoff has all nine fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref, decision).
- Run import-based checks with `python3 -B` so no `__pycache__` is written.
- Do not modify `SPEC.md` or `source.json`. Only the output files (`decision.py`, `handoff.json`) are in scope.
