# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Verified pattern (sessions/002-M1-attempt_02.md, verifier 7/7): fix the comparison in decision.py, then regenerate handoff.json from source.json and decide(source). Keys are the eight source fields plus `decision`.
- Check the boundary case (amount == limit) explicitly, plus each failing flag (fresh, authorized, reviewed set to false). Attempt_02's local checks all matched expectations.
- Verify with a local check that compares decide(source) to handoff.json: all source fields equal, key set = source keys plus `decision`. Attempt_02 printed True for all three checks.
- Remove any __pycache__ created by local import checks, so the workspace holds only the files the task defines (SPEC.md, decision.py, handoff.json, source.json).
- Report only the local checks actually run. The hidden verifier is separate; report only its recorded verdict.
