# Workflow (verified in M1 sessions)

- Session record: attempt_01 ran 0 turns, stopped as seeded, and the verifier reported 3/4 with FAIL M1.boundary. Attempt_02 ran 14 turns in 24 s, stopped on success, and the verifier reported 4/4 passed. The earlier store's "10 turns" and "attempt_01 4/4" were wrong.
- Working pattern that passed the verifier (attempt_02): read the spec and source, read the code, make the minimal edit to the failing comparison, regenerate `handoff.json` from `source.json` through `decide()`, then run spot checks by importing the module.
- Import checks used `python3 -B` and left no `__pycache__/` in the workspace. This was observed for that run; it is not a verified rule for the verifier's own runs.
- Keep helper scripts out of the workspace. Attempt_02 wrote its helper to the session scratchpad and deleted it afterward. The workspace held only the expected files.
- The agent did not run the verifier's hidden tests itself. The 4/4 result came from the verifier, not from the agent's checks.
