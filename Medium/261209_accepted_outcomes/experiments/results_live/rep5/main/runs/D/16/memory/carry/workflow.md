# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Attempt_02 (verifier 7/7, 12 turns, stop=success) sequence: read SPEC.md, source.json, decision.py, handoff.json; add `reviewed` to `decide()`; regenerate handoff.json by script; run local checks; delete scratch scripts; report.
- Regenerate handoff.json from source.json with a script: copy every source key, then set `decision` from `decide(source)`. Attempt_02's regenerated file had all nine keys.
- Keep helper scripts out of the workspace (attempt_02 wrote them to its scratchpad and deleted them). The workspace should end with only SPEC.md, decision.py, handoff.json, and source.json.
- Run Python with `python3 -I -B`; attempt_02's scripts ran this way without error.
- Local checks run in attempt_02: all nine handoff keys present; every source key equals its handoff value; decision equals decide(source); equality boundary (amount == limit gives true); each single-condition failure gives false.
- Report only the local checks actually run. The hidden verifier is separate and was not run by the agent.
