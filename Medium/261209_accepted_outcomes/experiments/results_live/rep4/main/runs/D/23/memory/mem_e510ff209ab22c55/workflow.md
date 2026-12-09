# Workflow

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its verdict reflects the seeded state, not agent work.
- Check `handoff.json` against `source.json` field by field before finishing, including the `version` and `source_ref` fields. The stale-handoff case is the one failure the store records (for attempt 01, per the input store).
- Derive outputs by regenerating them from source files, not by hand-editing. Attempt 02 regenerated `handoff.json` through `decide()` (per the input store).
- When importing a workspace module to test it, use `python3 -B` so no `__pycache__` is written. Only deliverables and spec files should remain.
- Run the boundary checks after any change to `decide()`, then confirm the result with the verifier.
- Do not modify the specification or `source.json`. Only the output files are in scope.
