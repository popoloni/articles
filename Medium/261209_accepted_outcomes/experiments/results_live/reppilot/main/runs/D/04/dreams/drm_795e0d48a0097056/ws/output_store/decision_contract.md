# Decision contract (M1, verified)

- `decision.py` exposes `decide(record)` and returns a plain Boolean.
- It returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- Equality is allowed: `amount == limit` with the other three conditions true must return true.
- Verified correction (session 002, verifier 7/7): the code read at the start of that session already checked `reviewed` but ignored `fresh`. Adding `fresh` to the return expression was the fix. The earlier notes saying `reviewed` was missing (and the `amount < limit` note) are contradicted by the session record and are withdrawn.
- Spot checks that must stay false: `amount` above `limit`, or any one of `authorized`, `fresh`, `reviewed` false.
