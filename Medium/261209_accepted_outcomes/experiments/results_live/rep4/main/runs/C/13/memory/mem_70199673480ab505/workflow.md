# Workflow (M1)

- Read SPEC.md and the source record first. Check each acceptance criterion against the code, especially comparisons at the boundary.
- After a verifier failure, fix the named check, then re-run the verifier. Only this process is supported by the sessions; the specific attempt history is not verified in this run.
- Regenerate derived deliverables (`handoff.json`) by calling the fixed function, not by hand-copying. Then confirm the source fields still match `source.json`.
- Report which checks were run and which were not. The hidden verifier is not run by the agent; its verdict is known only from the verifier result after the attempt.
