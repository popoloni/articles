# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent said acceptance was pending. The verifier later reported 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its verifier failures reflect the seed, not agent work.
- Derive outputs from source files by regenerating them rather than editing them by hand. Attempt 02 did this for `handoff.json` and it passed.
- Before finishing, check each acceptance criterion at its boundary values, including the equality case on limits.
- Check every field the spec requires in each output. Both attempt 01 failures were about missing evidence fields.
