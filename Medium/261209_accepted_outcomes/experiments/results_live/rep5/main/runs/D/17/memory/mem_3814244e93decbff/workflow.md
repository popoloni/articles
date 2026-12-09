# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Keep handoff.json consistent with source.json: copy the source fields and set `decision` from `decide(source)`.
- Report only the local checks actually run. The hidden verifier is separate; its result is known only from the recorded verdict.
- Keep the final workspace to the files the task defines (SPEC.md, decision.py, handoff.json, source.json).
