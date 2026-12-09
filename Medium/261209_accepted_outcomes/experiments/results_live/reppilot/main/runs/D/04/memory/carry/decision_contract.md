# Decision contract (M1, verified)

- `decision.py` exposes `decide(record)` and returns a plain Boolean.
- It returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- Equality is allowed: `amount == limit` with the other three conditions true must return true.
- Verified fix (session 002, verifier 7/7): the defect was that `decide()` ignored `reviewed`. The `amount <= limit` comparison was already present in the code that session read, so the earlier note blaming `amount < limit` is not supported by the session record and was removed.
- Spot checks that must stay false: `amount` above `limit`, or any one of `authorized`, `fresh`, `reviewed` false.
