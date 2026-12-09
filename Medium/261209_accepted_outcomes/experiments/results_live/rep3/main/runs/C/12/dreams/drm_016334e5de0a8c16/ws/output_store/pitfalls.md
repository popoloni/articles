# Pitfalls

- Limit comparison: AC-1.1 allows equality. Use `amount <= limit`. The `<` form failed M1.boundary in session 001 and was corrected in session 002.
- Stale handoff: a generated `handoff.json` can carry `decision: false` for a record that now passes. Recompute `decision` from `decide(source)` rather than keeping the old value.
- A passing verifier verdict on a 0-turn run with no transcript (session 001) is not evidence of implementation. Check the artifacts.
- Verifier verdicts can disagree with earlier store notes. Check the session file first.
- In session 002, only `decision.py` and `handoff.json` were changed. `SPEC.md` and `source.json` were left untouched.
- The agent did not run the verifier's hidden tests; its checks were its own local runs.
