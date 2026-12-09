# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Verified pattern (sessions/002-M1-attempt_02.md, verifier 7/7 after a 5/7 attempt_01):
  1. Make decide() check amount <= limit and all of authorized, fresh, reviewed.
  2. Regenerate handoff.json from source.json so it holds all eight source fields exactly plus `decision`.
  3. Run a local check comparing decide(source) to handoff.json, checking field equality and key set.
- Local checks in attempt_02 all printed True: decision matches handoff, fields equal, keys ok, amount == limit allowed, and each of reviewed/fresh/authorized set to false yields false.
- Run local Python with `-I -B` so no __pycache__ is written into the workspace. Attempt_02's Glob showed only SPEC.md, source.json, decision.py, and handoff.json.
- Report only the local checks actually run. The hidden verifier is separate; report only its recorded verdict.
