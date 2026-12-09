# Pitfalls

## Limit comparison: inclusive (M1) [spec-stated, not verified by a session]
- SPEC AC-1.1, as recorded in the store (SPEC.md not re-read in this dream): `decide(record)` returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Rule: use `<=` for the limit check, not `<`.
- Store history: an earlier attempt used `<` and is recorded as failing M1.boundary. The later attempt changed to `<=`.

## Verdict history conflict (open)
- `sessions/001-M1-attempt_01.md` says "Verifier after this attempt: 4/4 passed", but it has 0 executor turns, stop=seeded, and no transcript. It does not show an agent working through the task, so treat it as weak evidence.
- The store's record of 3/4 (FAIL M1.boundary) for that attempt has no session support here.
- The attempt_02 transcript and verdict are not in `sessions/`.
