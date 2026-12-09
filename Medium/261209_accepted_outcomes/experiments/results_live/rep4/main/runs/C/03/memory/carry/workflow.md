# Workflow (M1)

- Read SPEC.md and the source record first. Then check each acceptance criterion against the code, especially comparisons at the boundary.
- After a verifier failure, fix the named check, then re-run the verifier. Attempt_01 failed one check and attempt_02 passed all four after one targeted edit.
- Verify the fix with small inline checks (true case, over-limit case, and each false flag) before reporting. Report which checks were run and which were not (hidden tests).
- Use plain `python3` for local imports (see pitfalls.md).
