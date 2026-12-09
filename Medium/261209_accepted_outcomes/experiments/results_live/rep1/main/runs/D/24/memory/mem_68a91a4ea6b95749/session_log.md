# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: 0 turns, stop=seeded, no transcript.
- Verifier: 6/7 passed. FAIL M1.boundary (strict `<` rejects amount == limit).

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 11 turns, stop=success. Changed `<` to `<=` in decide(); regenerated handoff.json by script from source.json; ran boundary and handoff checks (self-checks only).
- Verifier: header records 7/7 passed. The transcript's final message says the verifier had not run; this conflict is unresolved.

## Cross-session pattern
- The boundary bug (`<` vs `<=`, AC-1.1) was the verifier failure in attempt_01 and was fixed in attempt_02.
- Handoff must be regenerated from source.json after any decide() change.

## Dropped
- Earlier claims not supported by these sessions: missing `fresh` gate, `reviewed` omitted, stale version 3, 5/7 verdict, R22/R18/R20/R21 examples, turn and cost figures.
</content>
