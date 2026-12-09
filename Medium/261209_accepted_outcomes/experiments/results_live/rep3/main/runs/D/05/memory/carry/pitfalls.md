# Pitfalls (verified)

## M1 decide() ignored `fresh` (verified fix in attempt_02)
- Spec AC-1.1: `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- The starting `decision.py` checked `amount <= limit`, `authorized`, and `reviewed`. It ignored `fresh`. (The earlier store said `reviewed` was the missing flag; the attempt_02 transcript shows `fresh` was missing.)
- Attempt_02 added `fresh` and the verifier returned 7/7.
- Attempt_01 failed the M1.evidence_fidelity check ("preserve the current source record exactly") in its session file. That file's header says 6/7. The memory store's earlier note of 5/7 with M1.evidence_fields also failing is not supported by the session file, so treat that count as unconfirmed.

## Stale handoff.json
- The starting `handoff.json` had `version` 0, while `source.json` has `version` 1. The corrected handoff must carry version 1.
- The earlier note that the starting handoff lacked `reviewed` is not supported: the attempt_02 transcript shows `reviewed: true` in that file. Only the stale version is confirmed.

## Boundary comparison (equality allowed)
- The spec requires `amount <= limit`, so equality passes. The starting code already used `<=`, and no boundary failure is recorded in any session.
- Attempt_02 confirmed `amount == limit` with all flags true returns True, and `amount` one over the limit returns False.
- Earlier entries claiming attempt_01 failed M1.boundary or used `<` have no support in the transcripts and were removed.
