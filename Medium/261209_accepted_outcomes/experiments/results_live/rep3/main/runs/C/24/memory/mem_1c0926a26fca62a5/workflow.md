# Workflow

- Evidence rule: count a run as evidence only if its transcript is on disk and its verifier verdict is recorded and consistent with it. Seeded 0-turn runs prove nothing.
- Procedure for M1, from attempt_02 (transcript on disk, verifier 4/4):
  1. Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` in the working directory. Do not edit `SPEC.md`.
  2. In `decide()`, change `amount < limit` to `amount <= limit`. Keep the other three flag checks.
  3. Regenerate `handoff.json` from `source.json` with `decision = decide(source)`, writing JSON with indent 2 and a trailing newline.
  4. Run boundary checks (use `python3 -B`): equal amount with all flags true gives True; amount above limit gives False; each flag False gives False.
  5. Remove `__pycache__` and any scratch files from the working directory.
  6. Report what was changed and checked. The agent did not run the hidden verifier, so the verifier's verdict is the only confirmation.
- Cross-session pattern: only one verified run exists so far, so the procedure above rests on a single verified attempt.
