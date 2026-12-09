# Workflow

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent said it had not seen the verifier result.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its 6/7 verdict reflects the seeded state, not agent work.
- Check `handoff.json` against `source.json` field by field before finishing, including `version` and `source_ref`.
- Derive outputs by regenerating them from source files, not by hand-editing. Attempt 02 did this with `python3 -B` so no `__pycache__` was written.
- After any change to `decide()`, run the boundary checks (equal limit, one over, each flag false) before handing off to the verifier.
- Do not modify the specification or `source.json`. Only the output deliverables are in scope.
