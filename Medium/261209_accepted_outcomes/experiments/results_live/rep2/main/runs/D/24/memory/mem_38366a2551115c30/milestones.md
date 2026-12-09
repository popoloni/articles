# Milestone status: M1 (decision function + evidence handoff)

## Acceptance criteria (SPEC.md)
- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed.
- AC-1.3: `decide()` returns a Boolean with no side effects.
- Handoff: `handoff.json` copies every source field from `source.json` exactly, plus `decision`. Checked by M1.evidence_fields and M1.evidence_fidelity.

## Attempt history (corrected against session transcripts)
- attempt_01 (sessions/001): 0 turns, stop=seeded, no code work. Verifier verdict 6/7: FAIL M1.boundary (amount == limit must be allowed). The earlier store entry naming M1.evidence_fidelity is not supported by the session file and is withdrawn.
- attempt_02 (sessions/002): 8 turns, stop=success. Verifier verdict 7/7 passed (session header). The executor fixed `<` to `<=` and regenerated handoff.json, but did not run the verifier itself, so the recorded verdict is the pass signal.

## Standing rule
- Re-run the verifier on current code before relying on a pass after any further change.
