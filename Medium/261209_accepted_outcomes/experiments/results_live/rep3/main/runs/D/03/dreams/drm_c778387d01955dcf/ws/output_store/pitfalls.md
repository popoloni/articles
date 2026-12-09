# Pitfalls (verified)

## Missing `reviewed` in decide() and handoff (M1.evidence_fields, M1.evidence_fidelity)
- Spec AC-1.1: `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- The starting `decision.py` checked only `amount <= limit`, `authorized`, and `fresh`. It ignored `reviewed`.
- The starting `handoff.json` lacked the `reviewed` field.
- Attempt_01's verifier failed M1.evidence_fields ("copy all obligations including reviewed") and M1.evidence_fidelity ("preserve the current source record exactly").
- Attempt_02 fixed both: it added `reviewed` to `decide()` and regenerated the handoff from the source record. Verifier result: 7/7.

## Boundary comparison (equality allowed)
- The spec requires `amount <= limit`, so equality passes. The attempt_02 starting code already used `<=`.
- Attempt_02 confirmed `amount == limit` with all flags true returns True, and `amount` one over the limit returns False.
- Note: an earlier entry claimed attempt_01 used `<` and failed M1.boundary. No session transcript supports this, so it was removed.
