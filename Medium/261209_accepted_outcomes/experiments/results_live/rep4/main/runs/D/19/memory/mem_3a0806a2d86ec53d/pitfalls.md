# Pitfalls (only corrections backed by session evidence)

## `decide(record)`: boundary behaviour is unverified

- Older notes say the strict comparison `amount < limit` rejected amount == limit, and that `<=` fixed it. No session file on disk shows this, so it is not curated as a verified correction.
- The specification's AC-1.1 is cited as requiring equality to pass. Check that requirement against the specification itself and verify it with a test; do not assume the earlier fix.
- Boundary cases to check: amount equal to limit, amount one over limit, and each of `authorized`, `fresh`, `reviewed` set false.

## Handoff must match the source record exactly; regenerate it

- Do not hand-edit `handoff.json`. Regenerate it from `source.json`, set `decision` from `decide()`, and check every field the spec requires.
- Do not reuse example records from notes (R14, R15, R16). Use whatever `source.json` contains.
