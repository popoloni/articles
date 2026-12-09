# Pitfalls (verified corrections only)

## `decide(record)` must check all four conditions (M1, AC-1.1)

- Spec: returns true only if `amount <= limit` (equality allowed) and `authorized`, `fresh` and `reviewed` are all true.
- Verified fix (attempt 02, verifier 7/7): the prior `decide()` checked `amount <= limit`, `authorized` and `reviewed` but ignored `fresh`. Adding `fresh` was the fix.
- Correction: the earlier note that the missing flag was `reviewed` is contradicted by the attempt 02 transcript, which shows `reviewed` already present. Its change was adding `fresh`.
- Correction: the earlier claim that attempt 02 changed `<` to `<=` is not supported. The file already used `<=`.
- Before finishing, test: equal amount (true), amount one over limit (false), and each of authorized/fresh/reviewed set false (false). Attempt 02 did this.

## Handoff must match the source record (M1)

- Verified fix (attempt 02, verifier 7/7): `handoff.json` was regenerated from `source.json`. It copies `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version` and `source_ref`, and sets `decision` by calling `decide()`.
- Sign of staleness: `handoff.json` had `version: 0` while `source.json` had `version: 1`.
- Attempt 01 failed `M1.evidence_fidelity` for the same class of problem. Do not hand-edit the handoff; regenerate it.
- Run Python with `-B` (or delete `__pycache__`) so no cache is left in the workspace.
