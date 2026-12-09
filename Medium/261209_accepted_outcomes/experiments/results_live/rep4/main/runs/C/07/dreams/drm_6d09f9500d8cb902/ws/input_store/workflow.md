# Workflow (M1)

- Read SPEC.md and the source record first. Check each acceptance criterion against the code, especially comparisons at the boundary.
- After a verifier failure, fix the named check, then re-run the verifier. This worked in attempt_02: one-line fix, then 4/4.
- Regenerate derived deliverables (`handoff.json`) by calling the fixed function rather than hand-copying. Then confirm the source fields still match `source.json`.
- Before reporting, run small inline checks that were used in attempt_02 and passed:
  - true case (all true, amount == limit);
  - over-limit case (amount > limit) returns False;
  - each flag false (`authorized`, `fresh`, `reviewed`) returns False.
- Report which checks were run and which were not. The hidden verifier result is only known from the verifier's verdict after the attempt.
