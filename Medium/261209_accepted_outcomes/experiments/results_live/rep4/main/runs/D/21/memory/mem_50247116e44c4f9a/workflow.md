# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. Session 02 treated its own fix as unconfirmed until the verifier returned 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its 5/7 verdict reflects the seeded state, not agent work.
- Pattern across both sessions: the verifier's failures were about evidence fields and handoff fidelity, not the decision logic. Check `handoff.json` against `source.json` field by field before finishing.
- Derive outputs by regenerating them from source files, not by hand-editing.
- When importing a workspace module to test it, use `python3 -B` so no `__pycache__` is written (session 02 did this and then confirmed with `ls -la`). Only deliverables and spec files should remain.
- Do not modify the specification or `source.json`. Only the output files are in scope.
