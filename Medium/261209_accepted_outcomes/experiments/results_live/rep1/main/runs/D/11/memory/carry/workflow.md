# Workflow (observed in M1 attempt_02)

- A shell command containing a brace next to a quote was rejected ("expansion obfuscation"). Write files with the Write tool instead.
- Writing a new scratch script inside the workspace was denied. Put scratch scripts in the session scratchpad and run them with `python3 -I`.
- Importing decision.py creates `__pycache__` in the workspace. Delete it so only deliverables remain (SPEC.md, decision.py, source.json, handoff.json).
