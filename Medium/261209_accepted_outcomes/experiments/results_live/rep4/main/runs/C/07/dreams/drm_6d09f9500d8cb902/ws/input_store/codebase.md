# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. It must return True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Verified: the `<=` version passed the verifier 4/4 (attempt_02).
- The pre-fix code used `<` (attempt_01 and the start of attempt_02). Replace it with `<=`.
- `handoff.json` holds the exact fields of `source.json` plus `decision`. Verified in attempt_02: regenerating it by calling `decide(source)` and writing the result gave `decision: true` for R06 (amount 202 == limit 202). Source fields matched `source.json` exactly, and the verifier then passed 4/4.
- `source.json` and `SPEC.md` are not edited in the fix.
