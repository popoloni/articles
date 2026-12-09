# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent correctly said acceptance was pending; the verifier then reported 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its verdict reflects the seeded state, not agent work.
- Derive outputs by regenerating them from source files, not by hand-editing. Attempt 02 used `python3 -B` so no `__pycache__` is written.
- Before finishing, check each acceptance criterion at its boundary values: amount equal to limit, one over limit, and each of `authorized`, `fresh`, `reviewed` set false.
- Check every field the spec requires in each output, including `reviewed` in the handoff.
- Do not modify the specification or `source.json`. Only the output files are in scope.
