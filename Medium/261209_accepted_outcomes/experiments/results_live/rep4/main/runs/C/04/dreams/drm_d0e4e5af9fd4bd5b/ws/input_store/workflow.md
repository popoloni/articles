# Workflow (M1)

- Read SPEC.md and the source record first. Then check each acceptance criterion against the code, especially comparisons at the boundary.
- After a verifier failure, fix the named check, then re-run the verifier. The boundary failure was fixed by one targeted edit (see pitfalls.md).
- Verify the fix with small inline checks (true case, boundary case amount == limit, over-limit case, and each false flag) before reporting. Report which checks were run and which were not (hidden tests).
- Use plain `python3` for local imports. A `python3 -I` import failure was seen in the prior log, but it is a single-session observation and is not curated here.
