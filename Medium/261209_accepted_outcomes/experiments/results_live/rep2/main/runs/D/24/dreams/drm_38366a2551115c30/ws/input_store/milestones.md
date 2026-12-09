# Milestone status: M1 (decision function + evidence handoff)

## Acceptance criteria (SPEC.md)
- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed.
- AC-1.3: `decide()` returns a Boolean with no side effects.
- Handoff: `handoff.json` copies every source field from `source.json` exactly, plus `decision`. Checked by M1.evidence_fields and M1.evidence_fidelity.

## Attempt history
- attempt_01 (sessions/001): 0 turns, stop=seeded, no code work.
  - Store records verifier verdict 6/7 (FAIL M1.evidence_fidelity only).
  - The session file header records "Verifier after this attempt: 7/7 passed." This conflicts with the store. Unresolved; re-run the verifier rather than relying on either value.
- attempt_02 (sessions/002): 9 turns, stop=success. Recorded verifier verdict 7/7 passed.
  - The session transcript is not in this job's sessions/ folder, so this entry rests on the store's record only.
  - The executor reported it could not run the verifier itself, so the recorded verdict is the pass signal.

## Standing rule
- Re-run the verifier on current code before relying on a pass after any further change.
