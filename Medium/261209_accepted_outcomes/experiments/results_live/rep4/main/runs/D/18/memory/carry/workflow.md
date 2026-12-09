# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. Recorded for attempt 02: the agent correctly said acceptance was pending, and the verifier then reported 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its 7/7 header reflects the seeded state, not agent work.
- Recorded for attempt 02 (carried from the prior store): outputs were derived from source files by regenerating them, not hand-editing. `handoff.json` was regenerated using `python3 -B` so no `__pycache__` is written.
- Before finishing, check each acceptance criterion at its boundary values: amount equal to limit, one over limit, and each of authorized, fresh, reviewed set false.
- Check every field the spec requires in each output, including `reviewed` in the handoff.
- Do not modify `SPEC.md` or `source.json`. Only the output files (`decision.py`, `handoff.json`) are in scope.
