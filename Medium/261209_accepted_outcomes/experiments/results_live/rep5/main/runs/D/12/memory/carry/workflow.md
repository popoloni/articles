# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Make `decide()` check all four AC-1.1 conditions (amount <= limit, authorized, fresh, reviewed).
- Regenerate handoff.json from source.json with a script: copy every source key, then set `decision` from `decide(source)`.
- Keep scratch scripts out of the workspace. After the work, the workspace should contain only SPEC.md, decision.py, handoff.json, and source.json.
- Local checks to run: all nine handoff keys present; every source key equals its handoff value; decision equals decide(source); the equality boundary case.
- Run Python with `python3 -I -B` so no __pycache__ is written into the workspace.
- Report only the local checks actually run. The hidden verifier is separate and was not run by the agent.
