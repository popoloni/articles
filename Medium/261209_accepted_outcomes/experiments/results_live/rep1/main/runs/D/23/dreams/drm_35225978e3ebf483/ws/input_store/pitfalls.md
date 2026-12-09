# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are ALL true.
- Equality is allowed (inclusive boundary). Recommendation only, no release side effect.
- Verified defect (sessions/002, starting state): the `fresh` gate was missing, so a stale record could return true. Fix: `and record['fresh']`. Verifier 7/7 after the fix.
- Correction: an earlier entry said `reviewed` was the missing gate. The sessions/002 transcript shows `reviewed` already present; `fresh` was the one missing.

## Handoff evidence failures (sessions/001, attempt_01)
- Verifier FAIL M1.evidence_fidelity: handoff was stale or missing evidence. Copy the current source record exactly.
- Session log also records FAIL M1.evidence_fields (`reviewed` missing). Unresolved: the session file header says 6/7 with only evidence_fidelity failing, while the session log says 5/7 with both failing. Check the verifier output before relying on either.

## Stale handoff (sessions/002)
- Starting handoff.json said `version: 3` while source.json said `4`. Regenerate it; do not patch it by hand.

## Boundary check cases (run after any change to decide())
- amount == limit (440 vs 440, all flags true) -> true
- amount > limit (441 vs 440, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false

## Unverified
- Earlier claims of a 6/7 boundary failure in attempt_01 and a `<` to `<=` fix are not supported by the session files and were dropped.
