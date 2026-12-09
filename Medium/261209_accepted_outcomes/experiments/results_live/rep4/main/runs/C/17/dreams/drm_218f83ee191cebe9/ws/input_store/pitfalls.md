# Pitfalls

## Limit check must be inclusive (M1)
- Source: SPEC AC-1.1 (spec text, not a session correction). `decide(record)` returns True only when `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality must pass.
- Do not use `<` for the limit check.
- No verified fail-then-fix history is on file. The only session (attempt_01) shows verifier 4/4 passed with 0 executor turns.
