# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- M1 sequence recorded for attempt_02 (verifier 7/7 per notes; transcript not in sessions/):
  1. Read the spec, `source.json`, `decision.py`, and `handoff.json`.
  2. Make the amount check inclusive (`amount <= limit`) and keep `authorized`, `fresh`, and `reviewed`.
  3. Regenerate `handoff.json` from `source.json` with a one-off `python3 -B` script: copy the eight AC-1.2 fields unchanged and set `decision` to the Boolean from `decide()`.
  4. Check that the key set is exactly the eight fields plus `decision`, that every field matches `source.json`, and that `decision` is the Boolean result of `decide(source)`.
- Check the boundary (`amount == limit`) first, since it is the failure the notes attribute to attempt_01.
- Run Python with `python3 -B` so no `__pycache__` is written.
