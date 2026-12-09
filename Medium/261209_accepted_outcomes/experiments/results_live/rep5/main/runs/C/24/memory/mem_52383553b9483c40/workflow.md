# Workflow (verified only)

- Check every status claim against the verdict line in a session file present on disk before recording it. Do not carry status forward from an earlier store. A "file absent" claim can also be stale, so recheck the file list.
- A session with stop=seeded and an empty transcript (0 turns) still has a verdict line. Use the verdict for status, but it is not evidence of how the work was done.
- A fix counts as verified only when its own attempt's session file is on disk and that file's verdict line supports the fix. attempt_02's 4/4 verdict verifies the attempt_01 boundary fix.
- Verify code with a plain `python3` run in the project directory, not `python3 -I` (see pitfalls.md).
