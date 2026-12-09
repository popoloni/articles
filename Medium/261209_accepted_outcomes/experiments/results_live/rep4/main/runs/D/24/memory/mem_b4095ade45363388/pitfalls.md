# Pitfalls

## `decide(record)`: the verified defect was strict `<` on the limit

- Attempt 02 transcript: the pre-fix code was `amount < limit and authorized and fresh and reviewed`. The defect was the strict comparison, which fails the boundary check (verifier 6/7 on attempt 01, `M1.boundary`). The earlier notes that said the defect was a missing `fresh` check are wrong: `fresh` was already checked.
- Fix: `amount <= limit`, with `authorized`, `fresh`, and `reviewed` all required true. Returns a Boolean. The verifier passed this in attempt 02 (7/7).
- Boundary checks run in attempt 02: 508 vs limit 508 with all flags true returns True; 509 returns False; each flag set false returns False.

## Handoff must match the source record; regenerate it

- The pre-fix `handoff.json` in attempt 02 was stale: `decision` was `false` although the spec gives true for R24. Regenerating it fixed this.
- Do not hand-edit `handoff.json`. Regenerate it from `source.json` (copy every field, including `version` and `source_ref`) and set `decision` from `decide()`.
- Do not reuse example records from notes. Use whatever `source.json` contains.
