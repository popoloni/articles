# Workflow (verified across sessions)

- Start by reading `SPEC.md`, `source.json`, and the existing `decision.py` and `handoff.json` in the workspace. Session 002 did this and found both problems.
- Check each function against the spec's boundary cases (equal, over, and each false flag) by running it directly. Session 002 did this and all cases matched AC-1.1.
- Before finishing, confirm `decide(source)` equals `handoff.json`'s `decision`, and that the source fields match the handoff.
- Remove `__pycache__` created by importing the module (session 002 did this).
- Session 002 took 11 turns and 18 s. Its verdict (4/4) is backed by the transcript.
