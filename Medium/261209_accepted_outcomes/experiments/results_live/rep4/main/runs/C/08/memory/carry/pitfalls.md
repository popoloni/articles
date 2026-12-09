# Pitfalls

## Amount limit comparison (M1): inclusive, but evidence is mixed
- Rule carried from the prior store: `decide(record)` returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed (SPEC AC-1.1, as cited earlier).
- Do not use `<` for the limit check.
- Evidence status (this run): the prior store cites attempt_01 as verifier 3/4 with FAIL M1.boundary, and attempt_02 as 4/4 after changing to `<=`. Neither attempt_02 nor a boundary-failure record is present in this run's sessions. The only session here, `001-M1-attempt_01.md`, reports "Verifier after this attempt: 4/4 passed" with 0 turns and no transcript. That conflicts with the 3/4 record. The 3/4 claim is therefore NOT re-verified; keep the `<=` rule as a check to apply, not as a confirmed verifier result.

## Stale claim
- An earlier log said attempt_01 passed 4/4, and a later correction said it was 3/4. This run's session file says 4/4. The conflict is unresolved; check the verifier record before relying on either value.
