# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. Session 02 reported its own fix as unconfirmed until the verifier returned 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its 6/7 verdict reflects the seeded state, not agent work.
- Derive outputs by regenerating them from source files, not by hand-editing.
- After importing a module in the workspace to test it, delete any `__pycache__` directory so only deliverables and spec files remain (done in session 02).
- Do not modify the specification or `source.json`. Only the output files are in scope.
