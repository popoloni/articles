# Pitfalls

## Verified correction (attempt_02, verifier 7/7)
- `decide()` omitted the `reviewed` check, and `handoff.json` omitted the `reviewed` field. Fix: require `reviewed` in `decide()` and regenerate `handoff.json`.
- The earlier claim that the bug was a strict `<` boundary is not supported. The attempt_02 transcript shows `<=` already in place. Keep `<=`; do not change the boundary.

## Pattern across sessions
- The missing `reviewed` check is the recurring defect. Attempt_01's evidence_fields failure names `reviewed`, and attempt_02 found it absent from both `decide()` and `handoff.json`. Check all four conditions in both places.

## Derived outputs
- Regenerate `handoff.json` by calling `decide()` on `source.json`, not by hand. Attempt_02 did this and the verifier passed.
- An earlier note said `handoff.json` had `"decision": false` before the fix. The attempt_02 transcript shows `"decision": true`, so that note is not supported.

## Warnings
- A seeded 0-turn run is not a pass. Attempt_01 did no work and the verifier failed it. Verify the code yourself.
