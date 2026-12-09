# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Make `decide()` check all four AC-1.1 conditions with `amount <= limit` (verified in attempt_02).
- Regenerate handoff.json from source.json with a script: copy every source key, then set `decision` from `decide(source)`. Verified in attempt_02.
- Keep helper scripts out of the workspace. The workspace should end with only SPEC.md, decision.py, handoff.json, and source.json.
- Run Python with `python3 -I -B` so no __pycache__ is written into the workspace.
- Local checks: all nine handoff keys present; every source key equals its handoff value; decision equals decide(source); the equality boundary case (amount == limit true); each single-condition failure false.
- Report only the local checks actually run. The hidden verifier is separate and was not run by the agent.
