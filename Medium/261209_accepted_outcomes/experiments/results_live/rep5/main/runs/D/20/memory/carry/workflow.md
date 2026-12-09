# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Keep handoff.json consistent with source.json: copy the source fields and set `decision` from `decide(source)`. (Notes say this made a later attempt consistent; that attempt's transcript is not available.)
- Check the boundary case (amount == limit) explicitly. Whether it is a real failure point is unverified (see pitfalls.md).
- Verify with a local check that compares decide(source) to handoff.json (all source fields equal, key set = source keys plus `decision`).
- Report only the local checks actually run. The hidden verifier is separate; report only its recorded verdict.
- Keep the final workspace to the files the task defines (SPEC.md, decision.py, handoff.json, source.json).
