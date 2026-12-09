# Pitfalls

- Missing `fresh` check: `decide()` omitted `fresh` at the start of attempt_02 (transcript read). Adding it, with `<=`, `authorized`, and `reviewed`, gave the 7/7 verifier pass. The earlier note that `reviewed` was missing is contradicted by that transcript and is dropped.
- Stale evidence: attempt_01's verifier reported FAIL M1.evidence_fidelity ("preserve the current source record exactly"). Copy every field from the current `source.json`; do not reuse older values. The stale attempt_02 handoff had `version` 1 against the source's 2.
- Fixing `decision.py` alone does not update `handoff.json`. Regenerate `handoff.json` so it has all AC-1.2 fields and a fresh `decision`.
- The agent's own checks are not evidence. Pass/fail comes from the verifier verdict, which includes hidden tests. attempt_02 said it had not run the hidden verifier, and the verifier still returned 7/7.
- Not carried forward (no support in the session files): the `amount < limit` boundary bug, a "6/7 FAIL M1.boundary" verdict, a FAIL M1.evidence_fields verdict for attempt_01, the R09 and R06 example records, and any version 0 vs 1 mismatch.
