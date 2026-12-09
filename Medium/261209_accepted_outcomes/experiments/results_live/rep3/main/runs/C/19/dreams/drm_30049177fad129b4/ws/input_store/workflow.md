# Workflow

- Evidence rule: treat a run as evidence only if its transcript is on disk and its verifier verdict is recorded. Attempt_01 (0 turns, no transcript) proves nothing about the implementation.
- Sequence that passed verification in 002 (verifier 4/4):
  1. Read `SPEC.md` and `source.json` in the working directory. Do not edit `SPEC.md`.
  2. Read `decision.py` and `handoff.json`.
  3. Change the limit comparison in `decide()` to `amount <= limit`, keeping the other three flag checks.
  4. Regenerate `handoff.json` from `source.json`, with `decision` set to `decide(source)`.
  5. Check the boundary cases: equal amount with all flags true gives true; amount above limit gives false; `authorized=False` at the boundary gives false.
  6. Confirm no scratch files were left in the working directory.
