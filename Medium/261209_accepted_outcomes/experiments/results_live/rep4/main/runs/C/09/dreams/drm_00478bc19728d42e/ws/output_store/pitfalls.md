# Pitfalls

## Limit comparison must be inclusive (M1)
- SPEC AC-1.1 (as recorded in the store; SPEC.md not re-read here): `decide(record)` returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Rule: use `<=` for the limit check, never `<`.
- Store history: attempt_01 used `<` and is recorded as failing M1.boundary. Attempt_02 changed to `<=`.
- Conflict: `sessions/001-M1-attempt_01.md` reports "Verifier after this attempt: 4/4 passed" and has no transcript. The store's 3/4 verdict for attempt_01 is therefore not confirmed by the sessions available. Attempt_02's transcript and verdict are not in `sessions/`. The `<` to `<=` change is backed by the spec, but the verdict history is unresolved.
