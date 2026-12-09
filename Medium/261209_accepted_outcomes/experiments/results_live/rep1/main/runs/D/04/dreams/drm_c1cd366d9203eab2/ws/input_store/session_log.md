# Session log: M1 release-decision recommendation

## M1, attempt_01
- Executor: 0 turns, 0 s, stop=seeded, cost $0.000. No agent transcript recorded.
- Verifier verdicts conflict between sources:
  - `sessions/001-M1-attempt_01.md`: 5/7. FAIL `M1.evidence_fields`, FAIL `M1.evidence_fidelity`.
  - Earlier store note: 6/7. FAIL `M1.boundary`.
- The session file is the primary record. Treat the boundary failure as unconfirmed.

## M1, attempt_02
- Executor: 10 turns, 18 s, stop=success, cost $0.004 (session file). Earlier note says 11 turns, 17 s; treat turn and time counts as unconfirmed.
- Changes (from transcript): added the `reviewed` check to `decide`, regenerated `handoff.json` from `source.json`, removed `__pycache__`.
- Verifier after this attempt: 7/7 passed. This is the verified correction. See `pitfalls.md`.

## Open questions
- attempt_01 executor ran 0 turns, so no agent work is recorded for it.
- An earlier note said the store was empty (0 files) before this dream, but input_store held 1 file. Unverified against store history.
