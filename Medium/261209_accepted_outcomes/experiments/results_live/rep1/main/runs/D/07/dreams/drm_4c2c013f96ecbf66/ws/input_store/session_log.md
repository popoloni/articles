# Session log: M1 release-decision recommendation

## M1, attempt_01
- Executor: 0 turns, stop=seeded, no transcript.
- Verifier (session file): 6/7 passed. FAIL M1.boundary (amount == limit must be allowed).
- The earlier 7/7 note conflicts with the session file; the session file wins. The earlier "M1.evidence_fidelity" and "M1.evidence_fields" notes are unsupported and dropped.

## M1, attempt_02
- Executor: 10 turns, stop=success, 13 s.
- Changed `decision.py`: `<` to `<=`. Regenerated handoff.json; decision went from false to true.
- Self-checks passed; the agent did not run the verifier.
- Verifier (session file): 7/7 passed.

## Open
- The per-check verdict for attempt_02 is only in the session header; no verifier log is present.
