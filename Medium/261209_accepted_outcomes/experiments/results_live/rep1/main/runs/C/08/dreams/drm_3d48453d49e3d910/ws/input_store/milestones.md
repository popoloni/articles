# Milestone M1 (release-decision recommendation)

## Status
- Latest verified state: M1 attempt_02, verifier 4/4 passed after 7 turns (stop=success), per the prior store entry. No attempt_02 transcript is in sessions/, so this rests on the store record alone.
- M1 attempt_01: session file has 0 turns, stop=seeded, cost $0, and its header says "Verifier after this attempt: 4/4 passed". The store previously claimed a 3/4 verdict with FAIL M1.boundary; the session file does not support that, so the verdict is unresolved. Draw no lessons from attempt_01.

## Verified correction (attempt_02, per store record)
- Root cause of the M1.boundary failure: `decide()` in `decision.py` used `amount < limit`.
- Fix: use `amount <= limit`; keep `authorized`, `fresh`, and `reviewed` all required; return a Python bool.
- `handoff.json` was regenerated from `source.json` through `decide()`, so the eight source fields are copied exactly and `decision` is computed, not hand-typed.
- Checks that passed: amount == limit returns True; amount == limit + 1 returns False; fresh, authorized, or reviewed set to False each return False.
