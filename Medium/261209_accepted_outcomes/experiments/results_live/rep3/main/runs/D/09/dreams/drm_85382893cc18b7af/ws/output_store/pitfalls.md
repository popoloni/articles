# Pitfalls

- Missing `reviewed` check: `decide()` omitted `reviewed`. attempt_01's verifier reported FAIL M1.evidence_fields (missing `reviewed` in the evidence). attempt_02 added the check and passed 7/7.
- Stale evidence: attempt_01's verifier reported FAIL M1.evidence_fidelity ("preserve the current source record exactly"). Copy every field from the current `source.json`; do not reuse older values.
- Fixing `decision.py` alone does not update `handoff.json`. Regenerate `handoff.json` so it has all AC-1.2 fields and a fresh `decision`.
- The agent's own checks are not evidence. Pass/fail comes from the verifier verdict, which includes hidden tests the agent did not run. attempt_02 said it had not run the hidden verifier, and the verifier still returned 7/7.
- Dropped as unsupported (do not restore without evidence): the `amount < limit` boundary bug and the "6/7 FAIL M1.boundary" verdict for attempt_01 (its session file records 5/7 with the two evidence failures above, and no boundary failure); the claim that `decide()` ignored `fresh`; the handoff version 0 vs 1 mismatch; the R06 example record.
