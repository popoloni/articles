# Pitfalls

- Limit comparison: `amount < limit` contradicts the inclusive limit in the spec (as quoted in the store). The prior store reports a verifier 3/4 FAIL on M1.boundary (equal amounts) and a change to `amount <= limit` that passed 4/4. Neither the failure nor the fix appears in a session file on disk, so check the current verifier result. `<=` is the spec-consistent choice either way.
- Handoff consistency: recompute `decision` from `decide(source)` each time instead of reusing old values. The store cites R14 (336 <= 338, all flags true) giving `decision: true`; this is unverified.
- A 0-turn, seeded run with no transcript (session 001) is not evidence of implementation. Its verdict reflects only seeded state.
- Local boundary checks are not the verifier's hidden tests. The verifier's verdict is the signal.
