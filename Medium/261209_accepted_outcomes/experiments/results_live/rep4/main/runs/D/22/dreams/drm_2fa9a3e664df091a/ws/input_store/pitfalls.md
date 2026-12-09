# Pitfalls (only corrections backed by session evidence)

## `decide(record)`: omitting `reviewed` is a verified defect

- Session 01 verifier failed `M1.evidence_fields` ("copy all obligations including reviewed") and `M1.evidence_fidelity` ("preserve the current source record exactly").
- Session 02 transcript: the pre-fix `decide()` checked `amount <= limit`, `authorized`, `fresh` but ignored `reviewed`, and `handoff.json` lacked the `reviewed` field.
- Fix verified by the session 02 verifier (7/7): add `and record['reviewed']` to `decide()`, and keep the Boolean return.
- Boundary cases to check on any change: amount == limit (true), amount one over limit (false), and each of `authorized`, `fresh`, `reviewed` set false (false).
- Note: an earlier note claimed strict `<` on the limit was the defect. No session transcript supports that, so it is dropped.

## Handoff must match the source record exactly; regenerate it

- Do not hand-edit `handoff.json`. Regenerate it from `source.json`, copying every required field (including `reviewed`), and set `decision` from `decide()`. Session 02 did this.
- Do not reuse example records from notes (R14, R15, R16, R20). Use whatever `source.json` contains.
