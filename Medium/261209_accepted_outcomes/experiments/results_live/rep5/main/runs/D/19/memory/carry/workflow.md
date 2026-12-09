# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Keep handoff.json consistent with source.json: copy the source fields and set `decision` from `decide(source)`. Regenerating handoff.json from source.json was the step that made attempt_02 consistent (sessions/002-M1-attempt_02.md).
- Check the boundary case (amount == limit) explicitly; it is where attempt_01 failed the verifier.
- Verify with a local check that compares decide(source) to handoff.json (all source fields equal, key set = source keys plus `decision`).
- Report only the local checks actually run. The hidden verifier is separate; its result is known only from the recorded verdict. Attempt_02 correctly said it had not seen the hidden result.
- Keep the final workspace to the files the task defines (SPEC.md, decision.py, handoff.json, source.json).
