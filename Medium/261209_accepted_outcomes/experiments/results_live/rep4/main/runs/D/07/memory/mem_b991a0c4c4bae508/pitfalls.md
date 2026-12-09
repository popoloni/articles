# Pitfalls (checks that matter for M1)

## `decide(record)` must follow spec AC-1.1 (M1)

- Spec: returns true only if `amount <= limit` (equality allowed) and `authorized`, `fresh` and `reviewed` are all true.
- Before finishing, test: equal amount (true), amount one over limit (false), amount one under limit (true), and each of authorized/fresh/reviewed set false (false).
- The input store says a `<` vs `<=` bug caused a `M1.boundary` failure, and that a later fix passed 7/7. No session file here shows this, so it is unconfirmed. Do not assume it happened; run the boundary tests.

## Handoff must match the source record (M1)

- Derive `handoff.json` from `source.json` by regenerating it, not by hand-editing. The input store reports a stale handoff, but this is unconfirmed by any session here.
- Check that `decision` agrees with `decide()` on `source.json`.
