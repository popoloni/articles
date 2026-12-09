# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Check each verifier verdict against the session record. Session 001 is 6/7 (FAIL M1.boundary); session 002 is 7/7 passed after the fix.
- Regenerate handoff.json from source.json with a script rather than retyping fields, then check that every source key matches.
- Run local assertions for the boundary cases in the spec (equality, one above limit, each flag false), and report only what was actually run. Local checks are not the hidden verifier.
- Run project imports with `python3 -I -B` and remove any __pycache__ afterwards.
- Attempt_02 wrote one edit to a wrong path that failed harmlessly. Confirm the workspace path before editing.
