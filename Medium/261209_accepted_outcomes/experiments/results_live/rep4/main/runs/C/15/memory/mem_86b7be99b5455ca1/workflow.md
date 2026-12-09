# Workflow (M1)

- Read SPEC.md and source.json first. Check each acceptance criterion against the code, especially boundary comparisons.
- After a verifier failure, fix the named check, then re-run the verifier.
- Regenerate handoff.json by calling `decide()` on source.json, not by hand-copying. Then confirm the source fields match source.json and `decision` equals `decide(source)`.
- Import decision.py with `sys.path.insert(0,'.')`; plain `python3 -I` fails.
- Delete any `__pycache__` created by the import.
- The hidden verifier is not run by the agent; its verdict arrives only after the attempt. Report it as pending unless a session file states it.
