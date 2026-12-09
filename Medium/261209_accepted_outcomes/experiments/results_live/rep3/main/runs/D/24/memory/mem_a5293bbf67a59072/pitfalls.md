# Pitfalls

- Boundary (verified in attempt_01, fixed in attempt_02): `decide()` must use `amount <= limit`. Using `<` fails M1.boundary. attempt_01 failed on this; attempt_02 passed 7/7 after the fix.
- Keep all four conditions in `decide()`: `amount <= limit`, `authorized`, `fresh`, `reviewed`.
- Regenerate `handoff.json` from `source.json`; do not patch fields by hand. Copy all eight AC-1.2 fields unchanged, then set `decision` from `decide(source)`.
- The agent's own checks are not acceptance evidence. attempt_02 did not run the verifier itself; only the independent verifier verdict counts.
- Unverified: the older memory note about M1.evidence_fidelity and the stale handoff `version` (3 vs 4). Neither appears in the session transcripts, so do not treat them as established.
