# Pitfalls

## Limit check should be inclusive (M1) — spec requirement, not session-verified
- Spec: SPEC AC-1.1 (as recorded in earlier notes; SPEC.md is not in the sessions folder). `decide(record)` returns True only when `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality passes.
- Session evidence: none in the current sessions. The earlier note that attempt_01 failed this boundary (verifier 3/4) is not supported by any session file present, so it is not recorded as a verified correction.
- Practical rule from the spec: use `<=` for the limit check and test `amount == limit`.

## Handoff regeneration — unverified, not kept as a lesson
- The earlier note that `handoff.json` must be regenerated via `decide()` after a fix comes from attempt_02, which is not present in sessions/. Treat it as untested.
