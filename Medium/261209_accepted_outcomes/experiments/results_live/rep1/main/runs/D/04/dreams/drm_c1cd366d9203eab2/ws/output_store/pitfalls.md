# Pitfalls (verified corrections only)

## M1 decide() and handoff.json
- Verified fix (M1 attempt_02, verifier 7/7): the pre-edit `decide` checked `amount <= limit`, `authorized`, and `reviewed`, but ignored `fresh`. The fix added `fresh`. Required result: true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true (SPEC AC-1.1).
- Keep `<=`: AC-1.1 allows equality. Check these cases: amount == limit gives true; amount > limit gives false; reviewed=False gives false; fresh=False gives false.
- Verified failure (M1 attempt_01, verifier 6/7): FAIL `M1.evidence_fidelity` ("preserve the current source record exactly"). That attempt recorded 0 executor turns, so no transcript shows the cause.
- Pattern across both attempts: handoff.json drifted from source.json (attempt_02 had `version: 0` where source.json has `version: 1`). Generate handoff.json from source.json; do not hand-edit it.

## Regenerating handoff.json (verified in attempt_02 transcript)
- Load source.json, copy every field, add `decision = decide(source)`, write indented JSON with a trailing newline.
- Verify: every source key equals the handoff value; handoff keys == source keys + `decision`.
- Working command: `python3 -B`, with `sys.path.insert(0, '.')` before `from decision import decide`. It printed `handoff ok`.
