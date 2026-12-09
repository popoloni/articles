# Pitfalls (verified corrections only)

## `decide(record)` must include `reviewed` (M1, AC-1.1)

- Verified failure: attempt_01 failed the evidence checks, which require `reviewed` to be carried through (`M1.evidence_fields`).
- Verified fix: attempt_02 started from a `decide()` that ignored `reviewed`. It added `reviewed` to the check. The verifier then passed 7/7.
- Spec (AC-1.1, as quoted in attempt_02): `decide(record)` returns true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true. Equality is allowed.
- Correction: the earlier note that attempt_02 changed `<` to `<=` is not supported. The file already used `<=` when attempt_02 read it. Its change was adding `reviewed`. No transcript shows `amount < limit`.
- Before finishing, test equal amount, one over the limit, and each flag false. Attempt_02 did this.

## Handoff file must match the source record (M1)

- Verified failure: attempt_01 failed `M1.evidence_fidelity` (stale or missing evidence) and `M1.evidence_fields` (`reviewed` missing).
- Verified fix in attempt_02: `handoff.json` was regenerated from `source.json`, copying `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version` and `source_ref`. `decision` came from calling `decide()`. The verifier passed 7/7.
- Working practice from one session: regenerate the handoff from the source instead of hand-editing it. Remove any `__pycache__` created by importing `decision.py`.
