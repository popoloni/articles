# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- In attempt_02 (the 7/7 run), the sequence was: read SPEC.md and source.json, read decision.py and handoff.json, change decide() to use `<=`, regenerate handoff.json by script, run local checks, report. It took 10 turns.
- Regenerate handoff.json from source.json with a script: copy every source key, then set `decision` from `decide(source)`.
- Keep helper scripts out of the workspace. The workspace should end with only SPEC.md, decision.py, handoff.json, and source.json.
- Run Python with `python3 -I -B`, and add `sys.path.insert(0, '.')` so the import of decision works.
- Local checks: all nine handoff keys present; every source key equals its handoff value; decision equals decide(source); the equality boundary case (amount == limit gives true); each single-condition failure gives false.
- Report only the local checks actually run. The hidden verifier is separate and was not run by the agent.
