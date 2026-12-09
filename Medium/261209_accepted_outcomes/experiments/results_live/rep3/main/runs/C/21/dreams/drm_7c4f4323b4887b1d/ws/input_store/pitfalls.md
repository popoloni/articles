# Pitfalls

- Seeded runs are not evidence. Session 001 had 0 turns, so its 3/4 verdict only describes the seeded code.
- Boundary equality is the known failure point. The seeded `amount < limit` rejects `amount == limit`, which AC-1.1 allows. Test an equal amount with all flags true before trusting a result.
- Derived artifacts: regenerate `handoff.json` from `source.json` through `decide()` after changing the logic. Do not hand-edit it.
- Dropped claim: an earlier note said the seeded `handoff.json` kept `decision: false`. The 002 transcript shows the seeded handoff already read `decision: true` for R20, so this was not observed. Regeneration is still the right step.
- Import checks create `__pycache__` in the working directory. Remove it, and any other scratch files, before finishing.
