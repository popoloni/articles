# Milestone M1 (release-decision recommendation)

## Status
- Latest verified state: M1 attempt_02, verifier 4/4 passed after 7 turns (stop=success).
- M1 attempt_01: no usable transcript (0 turns, stop=seeded, cost $0). Its only recorded verdict is 3/4 with FAIL M1.boundary. The session header is consistent with that verdict; the earlier "4/4" conflict is not supported by the session file. No lessons are drawn from attempt_01 beyond the boundary failure it reports.

## Verified correction (attempt_02)
- Root cause of the M1.boundary failure: `decide()` in `decision.py` used `amount < limit`.
- Fix: use `amount <= limit`; keep `authorized`, `fresh`, and `reviewed` all required; return a Python bool.
- `handoff.json` was regenerated from `source.json` through `decide()`, so the eight source fields are copied exactly and `decision` is computed, not hand-typed.
- Checks that passed: amount == limit returns True; amount == limit + 1 returns False; fresh, authorized, or reviewed set to False each return False.
