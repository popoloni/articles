# Milestone M1 (release-decision recommendation)

## Status
- Latest verified state: M1 attempt_02. Session file header: executor 11 turns, stop=success, verifier 4/4 passed. Its transcript is in sessions/002-M1-attempt_02.md. (The prior store entry said 7 turns and that no transcript existed; both were wrong.)
- M1 attempt_01: session file has 0 turns, stop=seeded, cost $0. Its header says "Verifier after this attempt: 3/4 passed" with FAIL M1.boundary. (The prior store entry said 4/4; the file does not show that.) There is no transcript, so it yields no procedural lessons. Its recorded failure matches the boundary bug fixed in attempt_02.

## Verified correction (attempt_02)
- Root cause of the M1.boundary failure: `decide()` in `decision.py` used `amount < limit`.
- Fix: use `amount <= limit` (the spec's AC-1.1 says equality is allowed). Keep `authorized`, `fresh`, and `reviewed` all required. Return a Python bool.
- `handoff.json` was regenerated from `source.json` through `decide()`. The eight source fields are copied exactly and `decision` is computed.
- Checks that passed inline: amount == limit returns True; amount == limit + 1 returns False; each of authorized, fresh, reviewed set to False returns False.
