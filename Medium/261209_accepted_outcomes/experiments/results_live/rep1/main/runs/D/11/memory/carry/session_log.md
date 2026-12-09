# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: no transcript recorded (seeded run, 0 turns).
- Verifier verdict: the session file header says 6/7 with FAIL M1.evidence_fidelity only. The earlier store said 5/7 with FAIL M1.evidence_fields as well. The two verdicts conflict; the evidence_fidelity FAIL is in both.
- The `FAIL M1.boundary` claim from earlier notes does not appear in the session file. Treat it as unverified.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 10 turns, 21 s, cost $0.006 per session file header. The earlier store said 8 turns; the header is the record.
- Changes: decide() rewritten to gate on amount <= limit and authorized, fresh, reviewed. handoff.json regenerated from source.json by script with all fields copied.
- Own checks passed. Verifier verdict: 7/7 passed. This is the verified fix.

## Pattern across attempts
- Verified failures: decide() not gating on all required conditions, and a stale or incomplete handoff.
- Verified fix: correct decide() plus a script-regenerated handoff, which passed 7/7.
