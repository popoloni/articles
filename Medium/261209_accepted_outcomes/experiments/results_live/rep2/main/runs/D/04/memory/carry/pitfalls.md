# Pitfalls (verified corrections only)

## decide() must check all four conditions
- The attempt_02 session shows decide() omitted the `reviewed` check. The fix added it: true only when amount <= limit, authorized, fresh, and reviewed all hold.
- The earlier note "keep the reviewed check unchanged" is contradicted by the session: `reviewed` was missing and had to be added. Verifier passed 7/7 after the change.

## Boundary comparison in decide()
- Verifier check M1.boundary failed in attempt_01: amount == limit must return true when the other conditions hold.
- Verified outcome (attempt_02, verifier 7/7): use `amount <= limit`.
- The cause "strict `amount < limit`" is reported in notes but not visible in the attempt_02 transcript, which already shows `<=`. Treat the cause as unconfirmed.
- Spot checks that passed: equal amount with all flags true -> True; amount one above limit -> False; unauthorized -> False.
- Lesson: when the spec says equality is allowed, test the exact boundary value explicitly before finishing.

## Handoff must match the source record
- attempt_01 verifier failed M1.evidence_fields (handoff lacked fields, including `reviewed`) and M1.evidence_fidelity (handoff must preserve the current source record exactly).
- attempt_02 regenerated handoff.json from source.json plus decide()'s result. It has all nine required fields and the verifier passed 7/7.
- Lesson: derive handoff output from the source record and the decision function, do not hand-edit it.
