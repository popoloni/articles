# Workflow (M1, verified by attempt_02)

Sequence in the passing attempt (attempt_02: 11 turns, 14 s, verifier 4/4):
1. List the working directory. Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` from there.
2. Compare `decide()` against AC-1.1. The `<` comparison must become `<=`.
3. Edit `decision.py` to use `<=`. Leave the other three conditions unchanged.
4. Regenerate `handoff.json` from `source.json` by calling `decide()` (attempt_02 used `python3 -B`). Do not hand-edit the `decision` value.
5. List the directory again. Confirm `source.json` and `SPEC.md` are unchanged.

Constraints: do not modify `SPEC.md` or `source.json`.

Attempt_01 stopped after 0 turns with no edits, so it provides no workflow evidence. Its only verified result is the verifier's FAIL on M1.boundary.
