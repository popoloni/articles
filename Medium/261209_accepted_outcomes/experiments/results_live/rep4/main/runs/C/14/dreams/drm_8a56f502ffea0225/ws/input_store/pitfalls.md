# Pitfalls

## Limit comparison must be inclusive (M1) [spec-backed; session evidence conflicts]
- SPEC AC-1.1, as recorded in the store: `decide(record)` returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Rule: use `<=` for the limit check. Never `<`. A `<` version fails the boundary case (amount == limit with all other flags true should be True).
- Conflict: the prior store said attempt_01 failed M1.boundary (3/4). `sessions/001-M1-attempt_01.md` now reports "Verifier after this attempt: 4/4 passed" with 0 executor turns and stop=seeded. The attempt_02 session file the store cites is not in this run's sessions/. So the failure-then-fix history is not verified here.

## Derived file can go stale after a source fix [unverified in this run]
- Prior store: `handoff.json` kept `decision: false` after the comparison was fixed. Regenerate it by calling `decide()` on the workspace `source.json`, not by hand-editing. The supporting attempt_02 transcript is not in this run's sessions/.
