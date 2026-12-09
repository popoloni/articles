# Memory status

- Sessions on disk: only `001-M1-attempt_01`. Its transcript is empty (header only, tool calls not included).
  - Header says: executor 0 turns, stop=seeded, verifier 7/7 passed.
  - Older memory entry says: verifier 6/7, FAIL M1.evidence_fidelity. This conflicts with the header and cannot be resolved from the files here. Treat the verdict as unconfirmed.
- `002-M1-attempt_02` is referenced in memory (verifier 7/7, `decide()` requires `fresh`, handoff regenerated) but has no file in `sessions/`. Its claims are unverified from transcripts.
- Latest record values (R22, amount/limit/version/source_ref) appear in memory only, with no transcript. Do not rely on them. Read `source.json` in the workspace.
