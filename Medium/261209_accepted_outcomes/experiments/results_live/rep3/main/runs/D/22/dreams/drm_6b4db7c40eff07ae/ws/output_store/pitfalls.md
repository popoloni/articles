# Pitfalls

- Verified (attempt_01, verifier 6/7): a handoff that does not preserve the current `source.json` exactly fails M1.evidence_fidelity. Copy values from the current file.
- Verified (attempt_02, verifier 7/7): `decide()` must require `fresh` in addition to `amount <= limit`, `authorized`, and `reviewed`. Check all four conditions.
- Stale handoff: a `version` value drifted (3 vs. source 4) in attempt_02's starting state. Regenerate the handoff instead of patching fields.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`, then set `decision` from `decide()`.
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts. attempt_02 said its checks passed but that acceptance was unconfirmed until the verifier ran.
- The spec allows equality (`amount == limit`). Keep `<=`. No session records a boundary-only fix.
