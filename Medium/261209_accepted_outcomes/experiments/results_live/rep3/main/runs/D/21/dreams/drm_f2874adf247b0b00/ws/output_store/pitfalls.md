# Pitfalls

- Verified (attempt_01, verifier 5/7): omitting `reviewed` from the evidence fields fails M1.evidence_fields. Copy all eight AC-1.2 fields, including `reviewed`.
- Verified (attempt_01, verifier 5/7): a handoff that does not preserve the current source record fails M1.evidence_fidelity. Copy values from the current `source.json` exactly.
- Verified (attempt_02, verifier 7/7): `decide()` must require `reviewed` in addition to `authorized` and `fresh`.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`, then set `decision` from `decide()`. Do not hand-edit individual fields.
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts. attempt_02 said its checks passed but that acceptance was unconfirmed until the verifier ran.
- The spec allows equality (`amount == limit`). Keep `<=`; attempt_02's transcript shows it was already present before its edit, and no session records a verified boundary-only fix.
