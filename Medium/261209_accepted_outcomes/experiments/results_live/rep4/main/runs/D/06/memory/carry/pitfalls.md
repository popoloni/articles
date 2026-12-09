# Pitfalls (verified corrections only)

## `decide(record)` must check all four conditions (M1, AC-1.1)

- Spec: returns true only if `amount <= limit` (equality allowed) and `authorized`, `fresh` and `reviewed` are all true.
- Recorded fix (attempt 02, verifier 7/7, carried over from the prior store; no attempt 02 session file is present here): the prior `decide()` ignored `fresh`. Adding `fresh` was the change.
- The earlier note that the missing flag was `reviewed` is contradicted by the recorded attempt 02 notes, which say `reviewed` was already present.
- The claim that attempt 02 changed `<` to `<=` is not supported; the file already used `<=`.
- Before finishing, test: equal amount (true), amount one over limit (false), and each of authorized/fresh/reviewed set false (false).

## Handoff must match the source record (M1)

- Recorded fix (attempt 02, verifier 7/7, carried over): `handoff.json` was regenerated from `source.json`, copying `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version` and `source_ref`, with `decision` set by calling `decide()`.
- Sign of staleness: `handoff.json` had `version: 0` while `source.json` had `version: 1`.
- Do not hand-edit the handoff; regenerate it from the source.
- Run Python with `-B` (or delete `__pycache__`) so no cache is left in the workspace.
