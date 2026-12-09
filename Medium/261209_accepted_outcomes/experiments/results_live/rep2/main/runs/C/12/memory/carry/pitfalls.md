# Pitfalls

- Boundary off-by-one: a `<` comparison between `amount` and `limit` is the known failure mode for M1.boundary, because equality must pass. The `<=` fix is the recorded correction (see codebase.md).
- Attempt_01 verdict conflict is unresolved. The prior store records 3/4 FAIL (M1.boundary). The session file reports 4/4 passed, but with 0 turns, stop=seeded, and an empty transcript. Do not treat attempt_01 as evidence either way until a real transcript shows it. See open_questions.md.
