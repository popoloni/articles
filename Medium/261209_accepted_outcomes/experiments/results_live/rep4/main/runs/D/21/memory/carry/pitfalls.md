# Pitfalls (only corrections backed by session evidence)

## `decide(record)`: strict `<` on the limit is a verified defect

- The session 01 verifier failed `M1.boundary`: amount == limit was rejected.
- Root cause (session 02 transcript): `decide()` used `record['amount'] < record['limit']`. The spec's AC-1.1 requires `amount <= limit`, with equality passing.
- Fix verified by the session 02 verifier (7/7): change to `<=`. Keep the Boolean return.
- Boundary cases to check on any change: amount == limit (true), amount one over limit (false), and each of `authorized`, `fresh`, `reviewed` set false (false).

## Handoff must match the source record exactly; regenerate it

- Do not hand-edit `handoff.json`. Regenerate it from `source.json` with `decide()` for the `decision` field, which is what session 02 did.
- Check every field the spec requires, including `reviewed`.
- Do not reuse example records from notes (R14, R15, R16). Use whatever `source.json` contains.
