# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. Session 02 treated its own fix as unconfirmed until the verifier returned 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its 6/7 verdict reflects the seeded state, not agent work.
- Pattern across both sessions: the only recorded verifier failure (session 01) was evidence fidelity, caused by a stale handoff. Check `handoff.json` against `source.json` field by field before finishing, including the `version` and `source_ref` fields.
- Derive outputs by regenerating them from source files, not by hand-editing. Session 02 regenerated `handoff.json` through `decide()`.
- When importing a workspace module to test it, use `python3 -B` so no `__pycache__` is written. Session 02 did this and confirmed with `ls -la`. Only deliverables and spec files should remain.
- Run the boundary checks after any change to `decide()`, then confirm the result with the verifier.
- Do not modify the specification or `source.json`. Only the output files are in scope.
