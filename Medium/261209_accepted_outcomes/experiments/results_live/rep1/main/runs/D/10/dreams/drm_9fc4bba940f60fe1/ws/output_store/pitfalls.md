# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1) — VERIFIED
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- It is a recommendation only (docstring: "not a release authorization"). It has no release side effect.
- Verified pass: attempt_02, independent verifier 7/7.

## Known failure modes (verified by verifier verdicts)
- A `decide()` that does not gate on every required flag fails the check. Gate on all three flags, not a subset.
- A handoff that is stale or missing source fields fails evidence checks (attempt_01: FAIL M1.evidence_fidelity in both recorded verdicts).

## Check cases after any change to decide()
- amount == limit (253 vs 253, others true) -> true
- amount < limit (269 vs 270, others true) -> true
- amount > limit (254 vs 253) -> false
- authorized=False, fresh=False, or reviewed=False (others true) -> false each

## Conflicts, unresolved
- Which flag the original code ignored is disputed. The attempt_02 transcript shows the agent saying `fresh` was ignored and handoff `version` was stale (1 vs 2). Earlier notes said `reviewed` was ignored. The fixed code checks all three, so the verified end state is what counts.
- Whether the original amount test was `<` is UNVERIFIED. No transcript shows that code. Do not rely on it.
