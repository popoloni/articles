# Pitfalls (verified corrections only)

## Dropping the `reviewed` check fails the verifier (verified)
- Verifier after attempt_01 (sessions/001-M1-attempt_01.md): 5/7 passed.
  - FAIL M1.evidence_fields: "missing evidence fields: copy all obligations including reviewed".
  - FAIL M1.evidence_fidelity: "stale or missing evidence: preserve the current source record exactly".
- Attempt_01 has no transcript, so the cause is taken from the verifier's messages only.
- Attempt_02 transcript (sessions/002-M1-attempt_02.md) shows the same gap: `decide()` checked `amount <= limit`, `authorized`, `fresh` but not `reviewed`, and `handoff.json` lacked the `reviewed` key.
- Fix applied in attempt_02: add `reviewed` to `decide()`, regenerate `handoff.json` from `source.json`. Verifier after attempt_02: 7/7 passed.

## Local checks are not the hidden verifier (verified)
- attempt_02 ran local checks only and reported that they were not the hidden verifier. The hidden verifier's result is known only from the recorded verdict.

## Removed as unsupported
- Earlier notes that a `<` vs `<=` boundary bug caused a failure, and that `sys.path.insert` was needed under `python3 -I`. Neither appears in the session transcripts: attempt_02 already had `<=` before any edit, and its `python3 -I -B` scripts ran without error.
