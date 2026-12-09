# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Check each recorded verifier verdict against the session file before relying on it. Session 001 shows 7/7 passed, not 6/7.
- Where a fix is made, regenerate derived output (such as handoff.json) from source data rather than retyping fields.
- Run local assertions for the boundary cases the spec names, and report only what was actually run.
- Remove __pycache__ created by importing project modules.
