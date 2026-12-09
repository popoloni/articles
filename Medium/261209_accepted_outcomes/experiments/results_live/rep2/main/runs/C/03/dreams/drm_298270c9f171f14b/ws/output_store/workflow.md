# Workflow notes (M1 release-decision recommendation)

## Session record (M1)
- attempt_01: executor ran 0 turns (stop=seeded, cost $0.000), no transcript body. Session file reports verifier 4/4 passed.
- attempt_02: recorded only in the prior store log (14 turns, stop=success, verifier 4/4). No session file for it was provided.

## Verified lessons
- The release-decision output is a recommendation only (AC-1.3). Neither file triggers a release side effect.
- Run one simple Bash command per call. A batched multi-check command returned a parse error in attempt_02 (per prior store); splitting the checks worked.

## Carried from prior store (not confirmed by sessions)
- Derived handoff: regenerate `handoff.json` by applying `decide()` to `source.json`, rather than hand-editing it.
- Cleanup: import checks create `__pycache__/`. Remove it before finishing.
