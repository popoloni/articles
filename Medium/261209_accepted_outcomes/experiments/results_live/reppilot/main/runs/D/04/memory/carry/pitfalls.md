# Pitfalls (verified)

- Missing `reviewed` condition: attempt 001 failed verifier checks M1.evidence_fields (missing `reviewed`) and M1.evidence_fidelity (stale handoff), 5/7 passed. Attempt 002 found the same gap in both decision.py and handoff.json and passed 7/7. Check `reviewed` in both places.
- Attempt 001 recorded no executor run (0 turns, stop=seeded), so its failures carry no implementation evidence of their own. Do not treat them as proof of a boundary defect; the earlier "M1.boundary" note was not supported by the session record and was removed.
- Handoff drift: `handoff.json` must match `source.json` field for field, plus `decision`. Regenerate it by calling `decide()` on the source record rather than hand-editing it.
- Scratch-file location: in attempt 002, a write one level above the workspace was refused. Keep scratch scripts in the session scratchpad or inside the workspace, and delete them afterward.
