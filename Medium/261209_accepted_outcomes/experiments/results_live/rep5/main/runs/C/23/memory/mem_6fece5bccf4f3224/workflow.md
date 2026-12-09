# Workflow (verified only)

- Check every status claim against the verdict line in a session file that is actually present before recording it. Do not carry status forward from an earlier store without that check.
- A session with stop=seeded and an empty transcript (0 turns) still has a verdict line. Use the verdict for status, but it is not evidence of how the work was done.
- Claims that a fix was verified by a later attempt need that attempt's session file on disk. Without it, record them as unverified.
