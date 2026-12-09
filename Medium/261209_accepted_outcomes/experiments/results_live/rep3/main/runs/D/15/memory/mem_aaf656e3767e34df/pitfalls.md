# Pitfalls

- Missing `reviewed` check (verified): session 001 (attempt_01) verifier verdict was 5/7, with FAIL M1.evidence_fields ("copy all obligations including reviewed") and FAIL M1.evidence_fidelity ("preserve the current source record exactly").
- Fix (verified): session 002 (attempt_02) added the `reviewed` check to `decide()`, added `reviewed` to `handoff.json`, and regenerated the handoff from `source.json`. Its verifier verdict was 7/7 passed.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`. A handoff missing `reviewed` fails both evidence checks.
- Keep the inclusive comparison `amount <= limit` (AC-1.1: equality allowed).
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts.
