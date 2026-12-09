# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: amount == limit is allowed.
- Recommendation only. No release side effect.
- Gate on all four conditions. Dropping `reviewed` is a verified defect (see below).

## Verified correction: missing `reviewed` gate (attempt_01 -> attempt_02)
- The pre-fix `decide()` checked only `amount <= limit`, `authorized`, and `fresh`. It ignored `reviewed`.
- Fix (attempt_02): add `and record['reviewed']`. The `<=` comparison was already correct and was not changed.
- attempt_02 verifier: 7/7 passed.

## Not supported: "strict < boundary bug"
- An earlier note claimed attempt_01 failed M1.boundary and that attempt_02 changed `<` to `<=`. The attempt_01 session file does not show this. Its verifier verdict is 5/7 with FAIL M1.evidence_fields and FAIL M1.evidence_fidelity.
- The attempt_02 transcript shows `<=` already present before its edit.
- Keep the inclusive boundary as a spec requirement to test. Do not record it as a past fix.

## Check cases after any change to decide()
- amount == limit (355 vs 355, all flags true) -> true
- amount < limit (354 vs 355, all flags true) -> true
- amount > limit (356 vs 355, all flags true) -> false
- authorized, fresh, or reviewed False (others true) -> false each
