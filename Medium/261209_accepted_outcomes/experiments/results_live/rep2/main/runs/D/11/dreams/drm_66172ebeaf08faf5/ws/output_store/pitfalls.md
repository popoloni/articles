# Pitfalls

## Verified correction (attempt_02, verifier 7/7 per store note)
- `decide()` omitted the `fresh` check. Fix: require all four of `amount <= limit`, `authorized`, `fresh`, `reviewed`.
- `handoff.json` was stale: `version` 1 against `source.json` version 2. Fix: regenerate it from `source.json`.
- Keep `<=`. The earlier claim of a strict `<` boundary bug is not supported.
- The earlier note that `reviewed` was missing from `decide()` is not supported; `reviewed` was present and `fresh` absent.

## Pattern across sessions
- Stale or missing evidence is the recurring defect: attempt_01's note cites M1.evidence_fidelity ("preserve the current source record exactly"), and attempt_02 found `handoff.json` out of date.
- Check that `handoff.json` matches `source.json` field for field (including `version` and `source_ref`), as well as the decision logic.

## Warnings
- A seeded 0-turn run has not been shown to be a pass. The attempt_01 transcript records 0 turns, yet its header reports 7/7 while the older store note reports 6/7. Verify the code yourself rather than relying on the seeded state.
