# Workflow (M1)

- Read SPEC.md and the source record first. Then check each acceptance criterion against the code, especially comparisons at the boundary.
- After a verifier failure, fix the named check, then re-run the verifier.
- Before reporting, run small inline checks: true case, boundary case (amount == limit), over-limit case, and each false flag. Report which checks were run and which were not (hidden tests).
