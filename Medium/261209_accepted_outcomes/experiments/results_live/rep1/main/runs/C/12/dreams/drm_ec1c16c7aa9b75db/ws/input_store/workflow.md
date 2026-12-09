# Workflow

## Verified
- None. No session transcript in this store confirms a procedure that fixed a failure.

## Unverified (do not treat as established)
- Read SPEC.md and source.json first; treat the spec as read-only.
- Inspect `decision.py` and `handoff.json` before editing.
- Reportedly regenerate `handoff.json` from `source.json` through `decide()` rather than hand-copying values. Not confirmed.
- Check the boundary (amount == limit), limit + 1, and each required flag set to False.
- Sessions with 0 turns yield no procedural lessons.
