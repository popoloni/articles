# Workflow

- Start by reading `SPEC.md`, `source.json`, and any existing `decision.py` and `handoff.json` in the workspace. Compare the existing code against the spec's inclusive/exclusive wording before changing anything.
- Check each function against the spec's boundary cases by running it directly: equal amount, amount over the limit, and each false flag.
- Regenerate `handoff.json` from `source.json` and `decide(source)`. Before finishing, confirm the source fields match the handoff and that `decision` equals `decide(source)`.
- Import with `python3 -B` (or remove `__pycache__` afterwards) so no cache files are left in the workspace.
- Treat a run as evidence only if its transcript is on disk and the verifier verdict is recorded. Attempt_01 (0 turns, no transcript) proves nothing about the implementation.
