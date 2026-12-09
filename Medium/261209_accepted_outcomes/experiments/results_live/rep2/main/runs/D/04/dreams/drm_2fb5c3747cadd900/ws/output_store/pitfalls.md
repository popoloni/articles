# Pitfalls (verified corrections only)

## decide() must check all four conditions
- In attempt_02 the starting decision.py was `amount <= limit and authorized and reviewed`. It ignored `fresh`. The fix added `fresh`, so decide() returns true only when amount <= limit, authorized, fresh, and reviewed all hold. Verifier passed 7/7.
- Earlier notes claiming `reviewed` was missing, or "keep the reviewed check unchanged", are contradicted by the transcript. The missing check was `fresh`.

## Boundary comparison in decide()
- Use `amount <= limit` (equality allowed per AC-1.1). The attempt_02 starting code already used `<=`, and the verified result passed.
- The claim that attempt_01 failed M1.boundary is not in the session record (its verdict was 6/7 on M1.evidence_fidelity). Treat it as unconfirmed.
- Lesson: when the spec allows equality, test the exact boundary value (amount == limit with all flags true) before finishing. Attempt_02 did this: equal -> True, one above -> False.

## Handoff must match the source record
- attempt_01 verifier failed M1.evidence_fidelity: the handoff must preserve the current source record exactly.
- In attempt_02 the stale handoff.json had `version: 0`, while source.json had `version: 1`. That mismatch is the kind of drift the check catches.
- Fix that passed: regenerate handoff.json from source.json plus decide()'s result (all source fields plus `decision`), not by hand-editing. Verifier passed 7/7.
