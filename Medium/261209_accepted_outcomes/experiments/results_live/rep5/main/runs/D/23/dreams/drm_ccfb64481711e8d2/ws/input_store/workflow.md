# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Pattern from sessions/002-M1-attempt_02.md (verifier 7/7; prior attempt_01 was 6/7 with M1.evidence_fidelity failing):
  1. Make decide() check amount <= limit and all of authorized, fresh, reviewed.
  2. Regenerate handoff.json from source.json so it holds all eight source fields exactly plus `decision`.
  3. Run a local check comparing decide(source) to handoff.json: field equality, key set, and each of authorized/fresh/reviewed set false yields false.
- Attempt_02's local checks all printed True (fields_equal, keys_ok, decision_matches, eq_allowed, and the false-blocks cases).
- Run local Python with `-I -B` so no __pycache__ is written into the workspace.
- Attempt_02 inspected the workspace with `ls -la` only.
- Report only the local checks actually run. The hidden verifier is separate; report only its recorded verdict. Its detailed checks are not visible.
