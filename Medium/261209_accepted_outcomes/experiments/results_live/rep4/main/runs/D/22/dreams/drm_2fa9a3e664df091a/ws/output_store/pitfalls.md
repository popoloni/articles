# Pitfalls (only corrections backed by session evidence)

## `decide(record)`: the verified defect was the missing `fresh` check

- Session 02 transcript: the agent reported that the pre-fix `decide()` ignored `fresh`, and that `handoff.json` was stale (version 3, while `source.json` has version 4).
- Fix verified by the session 02 verifier (7/7): `decide()` requires `amount <= limit` and `authorized`, `fresh`, and `reviewed` all true, and returns a Boolean.
- Boundary checks run in session 02: amount == limit (true), amount one over limit (false), and each of `authorized`, `fresh`, `reviewed` set false (false).
- Dropped: earlier notes said the defect was omitting `reviewed`, or strict `<` on the limit. Neither is supported by the session files. The session 01 failure was evidence fidelity, not a `reviewed` omission.

## Handoff must match the source record exactly; regenerate it

- Do not hand-edit `handoff.json`. Regenerate it from `source.json`, copying every required field, and set `decision` from `decide()`. Session 02 did this, and the verifier then passed 7/7.
- Verifier failure recorded in session 01: `M1.evidence_fidelity` ("preserve the current source record exactly"). A stale handoff causes this.
- Do not reuse example records from notes (R14, R15, R16, R20, R21). Use whatever `source.json` contains.
