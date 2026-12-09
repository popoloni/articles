# Pitfalls (verified corrections only)

## M1: `reviewed` must be carried through decide() and handoff.json
- Session 001 (attempt_01): verifier 5/7. FAIL M1.evidence_fields: "missing evidence fields: copy all obligations including reviewed". FAIL M1.evidence_fidelity: "preserve the current source record exactly". No transcript is available; this cause comes only from the verifier message.
- Session 002 (attempt_02): the agent found `decide()` checked amount, authorized, and fresh but not `reviewed`, and that handoff.json lacked `reviewed`. It fixed both. Verifier after this attempt: 7/7 passed.
- Rule: `decide(record)` returns true only when `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true.
- Rule: handoff.json must contain every field of source.json, unchanged (including `reviewed`), plus `"decision"` set to `decide()` on that record.

## M1: the amount-vs-limit check is inclusive
- SPEC AC-1.1 says equality is allowed, so use `amount <= limit`.
- Session 002's transcript shows `<=` already in place before the fix. No session records a boundary failure. An earlier note claimed one; that claim is not supported by the sessions and has been removed.
