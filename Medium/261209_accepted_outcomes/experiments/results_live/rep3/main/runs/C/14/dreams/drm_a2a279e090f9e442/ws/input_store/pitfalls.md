# Pitfalls

- Limit comparison: AC-1.1 (as quoted in the store) allows equality, so `amount <= limit` is the expected form. The store says `<` failed M1.boundary, but no session on disk shows this. Verify with a boundary test.
- Stale handoff: a generated `handoff.json` can carry a `decision` that no longer matches its source. Recompute `decision` from `decide(source)` rather than keeping the old value. (Store-reported; not confirmed by a session on disk.)
- A passing verifier verdict on a 0-turn run with no transcript (session 001) is not evidence of implementation. Check the artifacts.
- Verifier verdicts can disagree with store notes. Session 001's file says 4/4, while the store said 3/4. Check the session file first.
- The agent did not run the verifier's hidden tests; its checks were its own local runs. Local passing does not imply verifier passing.
