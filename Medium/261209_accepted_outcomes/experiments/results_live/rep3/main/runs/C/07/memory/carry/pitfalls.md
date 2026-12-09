# Pitfalls (verified)

- Strict inequality on the limit: using `<` instead of `<=` for amount vs limit fails the M1.boundary check. Use `<=`.
- Hand-typed evidence drifts: a `handoff.json` written by hand carried a stale `decision` value. Regenerate it from `source.json` by copying the record and adding `decision = decide(record)`, so the fields are not retyped.
- Leftover artifacts: importing `decision` from the workspace can create `__pycache__`. Remove it before finishing.
- Trust the session file over the store: an earlier store entry said session 001 passed 4/4. Its session file shows 3/4 with M1.boundary failing.
- Do not edit `SPEC.md` or `source.json`. Neither was changed in the verified attempt.
