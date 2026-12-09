# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent correctly said acceptance was pending; the verifier later reported 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its verifier result reflects the seed, not agent work.
- Derive outputs from source files by regenerating them rather than editing them by hand. Attempt 02 did this for `handoff.json` and it passed.
- Before finishing, check each acceptance criterion at its boundary values, including the equality case on limits.
- Check every field the spec requires in each output. Attempt 02 confirmed all nine handoff fields were present.
- After running import-based checks, remove `__pycache__` so no scratch artifacts are left in the workspace (attempt 02 did this).
- Do not modify `SPEC.md` or `source.json`. Only the output files (`decision.py`, `handoff.json`) are in scope.
- Pattern: the seeded workspace had two defects (`fresh` missing from `decide`, stale `version` in the handoff). Attempt 02 fixed both and passed. This pattern comes from the prior store and is only partly visible in the current session files.
