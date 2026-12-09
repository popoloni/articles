# Pitfalls

## `decide(record)`: the defect recorded in the store was the missing `fresh` check

- Per the input store (attempt 02 notes): the pre-fix `decide()` ignored `fresh`, and `handoff.json` was stale (version 3, while `source.json` has version 4). The attempt 02 transcript is not in `sessions/`, so this is not re-verified here.
- Fix reported as verified by the attempt 02 verifier (7/7): `decide()` requires `amount <= limit` and `authorized`, `fresh`, and `reviewed` all true, and returns a Boolean.
- Boundary checks recorded for attempt 02: amount == limit (true), amount one over limit (false), and each of `authorized`, `fresh`, `reviewed` set false (false).
- Dropped: earlier notes said the defect was omitting `reviewed`, or strict `<` on the limit. No session file supports either.

## Handoff must match the source record exactly; regenerate it

- Do not hand-edit `handoff.json`. Regenerate it from `source.json`, copying every required field, and set `decision` from `decide()`.
- Verifier failure recorded in the store for attempt 01: `M1.evidence_fidelity` ("preserve the current source record exactly"). The session file for attempt 01 does not show this failure. See `open_questions.md`.
- Do not reuse example records from notes (R14, R15, R16, R20, R21). Use whatever `source.json` contains.
