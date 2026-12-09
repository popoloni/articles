# Pitfalls (corrections backed by session evidence)

## `decide(record)`: amount equality must pass (spec AC-1.1)

- Defect seen in attempt 01: the verifier failed `M1.boundary` (6/7). The cause was the strict comparison `amount < limit`, which rejected amount == limit.
- Fixed in attempt 02 with `amount <= limit`; the verifier then reported 7/7.
- Correct rule: return true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true.
- Boundary checks run in attempt 02: equal amount with all flags true gives true; amount one over limit gives false; `authorized`, `fresh` or `reviewed` set false each gives false.
- Withdrawn: earlier claims that a missing `fresh` check or a `reviewed` omission caused failures. Neither appears in the session files.

## Handoff must match the source record exactly; regenerate it

- Attempt 02 regenerated `handoff.json` from `source.json` and set `decision` from `decide()`. The pre-fix handoff carried `decision: false` because of the boundary bug.
- Do not hand-edit. Regenerate from the source, add `decision`, and check every field the spec requires.
- Do not reuse example records from notes (R14, R15, R16). Use whatever `source.json` contains.
- Withdrawn: earlier claims of a `version` mismatch (2 vs 3) and a failed `M1.evidence_fidelity`. The session files do not support them.
