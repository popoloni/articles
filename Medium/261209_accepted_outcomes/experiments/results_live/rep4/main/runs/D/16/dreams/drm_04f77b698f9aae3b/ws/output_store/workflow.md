# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent correctly said acceptance was pending; the verifier then reported 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its 6/7 verdict reflects the seed, not agent work.
- Pattern across both sessions: the only failing checks were evidence checks (`M1.evidence_fidelity`), and the fix was to regenerate outputs from the source file, not hand-edit them.
- Derive outputs from source files by regenerating them rather than editing them by hand. Attempt 02 did this for `handoff.json`, using `python3 -B` so no `__pycache__` is written.
- Before finishing, check each acceptance criterion at its boundary values: amount equal to limit, one over limit, and each of authorized, fresh, reviewed set false.
- Check every field the spec requires in each output, including `reviewed` in the handoff.
- Do not modify `SPEC.md` or `source.json`. Only the output files (`decision.py`, `handoff.json`) are in scope.
