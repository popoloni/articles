# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is unconfirmed until the verifier reports.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns and still reported a 7/7 verifier pass, so a pass alone does not show agent work.
- Derive outputs from source files rather than editing them by hand.
- Check each acceptance criterion at its boundary values before finishing, including equality cases on limits.
- Run Python with `-B` so no `__pycache__` is left in the workspace (practice note, not tied to a session).
