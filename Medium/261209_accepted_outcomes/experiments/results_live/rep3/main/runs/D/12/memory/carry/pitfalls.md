# Pitfalls

- Stale evidence: copy every field from the current `source.json`; do not reuse older values. A prior-store note says an older handoff had `version` 1 against the source's 2 (unverified in this dream).
- Fixing `decision.py` alone does not update `handoff.json`. Regenerate `handoff.json` so it has all AC-1.2 fields and a fresh `decision`.
- The agent's own checks are not evidence. Pass/fail comes from the verifier verdict, which includes hidden tests.
- Missing `fresh` check: a prior-store note says `decide()` omitted `fresh` in an earlier attempt. This dream's session files do not show it, so treat it as unconfirmed.
- Not carried forward (no support in the session files): the `amount < limit` boundary bug, any "FAIL M1.boundary" or "FAIL M1.evidence_fields" verdict, and the R09/R06 example records.
