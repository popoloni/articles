# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its verdict reflects the seeded state, not agent work.
- Derive outputs by regenerating them from source files, not by hand-editing.
- Check every field the spec requires in each output, including `reviewed` in the handoff.
- Do not modify the specification or `source.json`. Only the output files are in scope.
