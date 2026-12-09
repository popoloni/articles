# Workflow (M1)

- Read SPEC.md and source.json first. Check each acceptance criterion against the code, especially boundary comparisons.
- After a verifier failure, fix the named check, then re-run the verifier. Verified: attempt_01 (3/4, M1.boundary FAIL) -> attempt_02 (fix to `<=`) -> verifier 4/4.
- Regenerate handoff.json by calling `decide()` on source.json, not by hand-copying. Then confirm the source fields match source.json and `decision` equals `decide(source)`. attempt_02 did this and both checks passed.
- Import decision.py with `sys.path.insert(0,'.')`; plain `python3 -I` fails (see pitfalls.md).
- Delete any `__pycache__` created by the import. attempt_02 did this.
- Report which checks were run. The hidden verifier is not run by the agent; its verdict arrives only after the attempt. attempt_02 reported its verdict as pending.
