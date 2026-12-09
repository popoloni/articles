# Pitfalls

## Verified correction (attempt_02, verifier 7/7)
- `decide()` omitted the `fresh` check. Fix: require all four of `amount <= limit`, `authorized`, `fresh`, `reviewed`.
- `handoff.json` was stale: `version` 1 against `source.json` version 2. Fix: regenerate it from `source.json`.
- Keep `<=`. The attempt_02 transcript shows it was already in place, so the earlier claim of a strict `<` boundary bug is not supported.
- The earlier note that `reviewed` was missing from `decide()` is not supported. The transcript shows `reviewed` present and `fresh` absent.

## Pattern across sessions
- Stale or missing evidence is the recurring defect. Attempt_01 failed M1.evidence_fidelity ("preserve the current source record exactly"), and attempt_02 found `handoff.json` out of date with `source.json`.
- Check that `handoff.json` matches `source.json` field for field (including `version` and `source_ref`), as well as the decision logic.

## Warnings
- A seeded 0-turn run is not a pass. Attempt_01 did no work and the verifier scored it 6/7. Verify the code yourself.
