# Workflow (M1)

- Read SPEC.md and the source record first. Check each acceptance criterion against the code, especially comparisons at the boundary.
- After a verifier failure, fix the named check, then re-run the verifier.
- Regenerate derived deliverables (`handoff.json`) by calling the fixed function rather than hand-copying, then confirm source fields still match `source.json`.
- Suggested pre-report checks (from earlier notes; not re-run or verified in this run): true case with amount == limit; amount > limit returns False; each flag false (`authorized`, `fresh`, `reviewed`) returns False.
- Report which checks were run and which were not. The hidden verifier result is only known from the verifier's verdict after the attempt.
