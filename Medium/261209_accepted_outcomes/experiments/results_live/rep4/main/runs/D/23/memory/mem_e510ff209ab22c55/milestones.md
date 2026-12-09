# Milestones

## M1: release-decision recommendation (from specification)

- Latest verified state: attempt 02 (`002-M1-attempt_02`), verifier 7/7, executor 7 turns, 11 s, stop=success, cost $0.003. Source: input store. The attempt 02 transcript is not in `sessions/`, so this is carried over, not re-checked this run.
- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, stop=seeded, cost $0.000. No agent work. The session file header records "Verifier after this attempt: 7/7 passed". The input store records 6/7 with `M1.evidence_fidelity` failing. These conflict. See `open_questions.md`.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded, do not use: source records R14, R15, R16, R20, R21. The current source record is R22.

## Current M1 state (per attempt 02 in input store)

- `decision.py` `decide(record)` returns true only when `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality on the limit passes.
- `handoff.json` regenerated from `source.json`: R22, amount 473, limit 474, authorized/fresh/reviewed true, version 4, `source_ref` EVID-22-v4, `decision: true`.
