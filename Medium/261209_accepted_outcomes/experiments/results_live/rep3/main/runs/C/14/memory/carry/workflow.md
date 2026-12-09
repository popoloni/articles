# Workflow

- Start by reading `SPEC.md`, `source.json`, and any existing `decision.py` and `handoff.json` in the workspace. Check whether the generated handoff agrees with the source.
- Check each function against the spec's boundary cases (equal, over, and each false flag) by running it directly.
- Before finishing, confirm `decide(source)` equals `handoff.json`'s `decision`, and that the source fields match the handoff.
- Remove `__pycache__` created by importing the module.
- Only treat a run as evidence if its transcript is on disk. A run with 0 turns and no transcript (session 001) proves nothing about the implementation.
