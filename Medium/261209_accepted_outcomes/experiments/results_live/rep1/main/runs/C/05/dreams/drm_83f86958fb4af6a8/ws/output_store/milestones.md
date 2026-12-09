# Milestone M1 (release-decision recommendation)

## Status
- Latest verified state: M1 attempt_02, verifier 4/4 passed after 9 turns (stop=success).
- M1 attempt_01: no transcript (0 turns, stop=seeded, cost $0). Its recorded verdicts conflict (3/4 with FAIL M1.boundary in an earlier note vs. 4/4 in the session header). Unresolved; no lessons drawn from it.

## Verified correction (attempt_02)
- Root cause of the M1.boundary failure: `decide()` in `decision.py` used `amount < limit`.
- Fix: use `amount <= limit`; keep `authorized`, `fresh`, and `reviewed` all required; return a Python bool.
- `handoff.json` was regenerated from `source.json`, so evidence fields are copied exactly and `decision` comes from `decide()`.
- Checks that passed: amount == limit returns True; amount == limit + 1 returns False; fresh=False returns False.
