# Pitfalls (only where a verifier verdict or session transcript is on record)

## Boundary: `<` instead of `<=` in decide() (verified correction, attempt_02)
- Starting `decide()` used `record['amount'] < record['limit']`, which rejects amount == limit.
- AC-1.1 allows equality. This caused the verifier failure M1.boundary in attempt_01 (6/7).
- Fix: use `<=`. Verifier verdict after attempt_02: 7/7 passed.
- Correction: the earlier note saying `<` was "not a defect" is withdrawn; the transcript shows the starting code used `<`.

## Stale handoff.json (verified correction, attempt_02)
- Starting `handoff.json` had `decision: false` for R24 (amount = limit = 508, all flags true), derived from the `<` bug.
- After the fix it was regenerated from `source.json` through `decide()`, giving `decision: true`.
- Do not hand-edit `handoff.json`; regenerate it (see workflow.md).
- Correction: the earlier note about a missing `fresh` check and `version: 3` is withdrawn. The attempt_02 transcript shows the starting `decide()` already checked `fresh`, and the starting handoff.json already had `version: 4` and `source_ref`.

## Warnings
- A 0-turn seeded run (attempt_01) does no code work; its verdict is not evidence that code was fixed.
- Executor self-reports of success are not the pass signal. attempt_02 said it had not run the verifier. Only the verifier verdict counts.
- Recurring pattern: both recorded failures or fixes concerned the decision comparison feeding handoff.json. After any change to `decision.py` or `source.json`, check handoff fidelity.
