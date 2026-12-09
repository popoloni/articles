# Pitfalls

- Limit comparison: the spec quotes an inclusive limit, so use `amount <= limit`. Using `amount < limit` contradicts that wording. No verified session confirms a failure or a fix for this, so this rests on the spec wording alone.
- Handoff consistency: recompute `decision` from `decide(source)` each time instead of reusing an old value. A specific past example (R14) is unverified and is not used here.
- A 0-turn, seeded run with no transcript (session 001) is not evidence of implementation. Its verdict reflects only seeded state.
- Local boundary checks are not the verifier's hidden tests. The verifier's recorded verdict is the signal.
