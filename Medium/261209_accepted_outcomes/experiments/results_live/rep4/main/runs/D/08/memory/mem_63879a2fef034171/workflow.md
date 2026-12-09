# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns, so a seeded state with no work done should not be read as agent progress.
- Derive outputs from source files by regenerating them rather than editing them by hand (attempt 02 did this for `handoff.json`).
- Check each acceptance criterion at its boundary values before finishing, including the equality case on limits. The attempt 01 failure was on this boundary.
