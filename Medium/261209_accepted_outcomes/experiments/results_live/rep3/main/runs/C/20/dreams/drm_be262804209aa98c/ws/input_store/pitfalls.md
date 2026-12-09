# Pitfalls

- Seeded runs are not evidence. Session 001 had 0 turns and no transcript, so its verifier verdict reflects only seeded state, whatever the count.
- Boundary equality is the likely failure point. The seeded `amount < limit` is the suspected cause of FAIL M1.boundary in the old store. The spec, as quoted, requires `amount <= limit`. Check this with a boundary case (equal amount, all flags true) before trusting any result.
- Derived artifacts can keep stale results. The old store says `handoff.json` kept `decision: false` after the source logic was fixed, and that regenerating it from `source.json` via `decide()` was needed. Verify derived files after changing the source.
- Verdict conflict: the session 001 header says 4/4, and the old store said 3/4. Do not rely on either number until a transcript-backed run settles it.
