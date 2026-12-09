# Workflow (verified only)

- Check every status claim against the verdict line in the session file before recording it. The prior store misreported attempt_01 as 4/4 when its verdict was 3/4.
- A session with stop=seeded and an empty transcript (0 turns) still has a verdict line. Use the verdict, but do not treat it as evidence of how the fix was made.
- After a fix, run the boundary cases the verifier names (equal, over, unauthorized, stale, unreviewed) before reporting. Attempt_02 did this, and the verifier then passed 4/4.
