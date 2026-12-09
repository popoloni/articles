# Pitfalls

- Evidence fidelity: a handoff that does not preserve the current `source.json` exactly fails M1.evidence_fidelity (reported by the attempt_01 verdict, which conflicts with its header; see status.md). Copy values from the current file.
- `decide()` must check all four conditions: `amount <= limit`, `authorized`, `fresh`, and `reviewed`. Reported as a verifier-passing fix, but the transcript is not on disk.
- Stale `version` in handoff (memory reports 3 vs. source 4). Regenerate the handoff instead of patching fields.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`, then set `decision` from `decide()`.
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts.
- The spec allows equality (`amount == limit`). Keep `<=`.
