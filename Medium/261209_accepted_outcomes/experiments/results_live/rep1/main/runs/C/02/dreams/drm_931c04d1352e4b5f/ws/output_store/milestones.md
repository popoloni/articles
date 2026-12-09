# Milestone M1 (release-decision recommendation)

## Status
- M1 attempt_01: verifier reported 3/4 passed. FAIL M1.boundary (amount == limit must be allowed when all other conditions hold). Executor recorded 0 turns and no transcript, so no working steps are known. This replaces the earlier note that attempt_01 passed 4/4; that note was wrong.
- M1 attempt_02: verifier reported 4/4 passed after 9 turns (stop=success). This is the latest verified state of M1.

## Verified correction (attempt_02)
- Root cause of the boundary failure: `decide()` in `decision.py` used `amount < limit`.
- Fix: use `amount <= limit`, keep `authorized`, `fresh`, and `reviewed` all required, and return a Python bool.
- `handoff.json` was regenerated from `source.json`, so evidence fields are copied exactly and `decision` comes from `decide()`.
- Checks that passed: amount == limit returns True; amount == limit + 1 returns False; fresh=False returns False.

## Memory store
- The input store held no prior entries except this milestone note, which is merged and corrected above.
