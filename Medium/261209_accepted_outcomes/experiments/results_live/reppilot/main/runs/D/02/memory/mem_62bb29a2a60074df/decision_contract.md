# Decision contract (M1, verified)

- `decision.py` exposes `decide(record)` and returns a plain Boolean.
- It returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- Equality is allowed: `amount == limit` with the other three conditions true must return true.
- Verified fix (session 002, verifier 7/7): the defect was `amount < limit`; changing it to `<=` passed the boundary check.
- Spot checks that must stay false: `amount` above `limit`, or any one of `authorized`, `fresh`, `reviewed` false.
