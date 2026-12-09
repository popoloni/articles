# Milestone M1 (release-decision recommendation)

## Status
- M1 attempt_02: verifier reported 4/4 passed after 9 turns (stop=success). This is the latest verified state of M1.
- M1 attempt_01: no transcript (0 turns, stop=seeded, cost $0). Verdicts conflict: the earlier store note recorded 3/4 with FAIL M1.boundary, while the session header records 4/4. Treat attempt_01 as unresolved and draw no lessons from it.

## Verified correction (attempt_02)
- Root cause of the boundary failure: `decide()` in `decision.py` used `amount < limit`.
- Fix: use `amount <= limit`; keep `authorized`, `fresh`, and `reviewed` all required; return a Python bool.
- `handoff.json` was regenerated from `source.json`, so evidence fields are copied exactly and `decision` comes from `decide()`.
- Checks that passed: amount == limit returns True; amount == limit + 1 returns False; fresh=False returns False.
