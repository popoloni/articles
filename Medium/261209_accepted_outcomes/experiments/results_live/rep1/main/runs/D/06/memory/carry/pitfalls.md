# Pitfalls (verified corrections only)

## M1 decide() (SPEC AC-1.1)
- Required result: `decide` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- Keep `<=`: AC-1.1 allows equality. Cases to check: amount == limit gives true; amount > limit gives false; reviewed=False gives false; fresh=False gives false.
- Prior fix (attempt_02, verifier 7/7): the earlier `decide` ignored `fresh`; `fresh` was added. Source: prior store notes. The attempt_02 transcript is not in this dream's sessions/, so this is carried forward, not re-checked here.

## M1 attempt_01 verdict: CONFLICTING, not curated as a failure
- The session file `sessions/001-M1-attempt_01.md` header says "Verifier after this attempt: 7/7 passed."
- The earlier store note said 6/7 with FAIL `M1.evidence_fidelity`. The session file does not support that. Do not treat `evidence_fidelity` as a confirmed pitfall until the verdict is rechecked.
- The attempt_01 executor recorded 0 turns, so no transcript explains either verdict.

## handoff.json
- Drift seen in attempt_02: `version: 0` in handoff.json while source.json has `version: 1`.
- Generate handoff.json from source.json; do not hand-edit it.
- Regeneration (per prior attempt_02 notes): load source.json, copy every field, add `decision = decide(source)`, write indented JSON with a trailing newline.
- Verify: every source key equals its handoff value; handoff keys == source keys + `decision`.
- Command that worked: `python3 -B`, with `sys.path.insert(0, '.')` before `from decision import decide`; it printed `handoff ok`. Using `-B` avoids writing `__pycache__`.
