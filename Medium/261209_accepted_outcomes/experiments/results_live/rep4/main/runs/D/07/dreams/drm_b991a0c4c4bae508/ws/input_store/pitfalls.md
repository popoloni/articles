# Pitfalls (verified corrections only)

## `decide(record)` must use `<=` and check all four conditions (M1, AC-1.1)

- Spec: returns true only if `amount <= limit` (equality allowed) and `authorized`, `fresh` and `reviewed` are all true.
- Verified failure (attempt 01, verifier 6/7, `M1.boundary`): the code used `amount < limit`, so amount == limit returned false.
- Verified fix (attempt 02, verifier 7/7): changed `<` to `<=`. The `authorized`, `fresh` and `reviewed` checks were already present and were left unchanged. Earlier notes that `fresh` was missing or that `reviewed` was missing are contradicted by the transcript.
- Before finishing, test: equal amount (true), amount one over limit (false), amount one under limit (true), and each of authorized/fresh/reviewed set false (false).

## Handoff must match the source record (M1)

- Verified (attempt 02, verifier 7/7): `handoff.json` was regenerated from `source.json`, copying `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version` and `source_ref`, with `decision` set by calling `decide()`.
- Sign of staleness: `decision` was false while `source.json` gave a true result. (The earlier "version: 0" note is not supported; the handoff already had version 1.)
- Do not hand-edit the handoff; regenerate it from the source.
- Run Python with `-B` so no `__pycache__` is left in the workspace.
