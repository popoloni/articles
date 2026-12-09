# Pitfalls (corrections backed by session evidence)

## `decide(record)` must require authorized, fresh and reviewed (spec AC-1.1)

- Defect recorded for attempt 02 (carried from the prior store; attempt 02 transcript not in this run's sessions): the pre-fix `decide` omitted `fresh`. The fix was made and the verifier then reported 7/7.
- Correct rule: return true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true.
- Boundary checks recorded for attempt 02: amount equal to limit gives true; amount one over limit gives false; `fresh`, `reviewed` or `authorized` set false each gives false.
- Unsupported and removed: the claim that a `reviewed` omission caused attempt 01 failures. The attempt 01 session shows no failures and has no transcript.

## Handoff must match the source record exactly; regenerate it

- Recorded for attempt 02 (carried from the prior store): the pre-fix handoff had `version` 2 against the source's 3. Regenerating `handoff.json` from `source.json` fixed it.
- Unsupported and removed: the claim that attempt 01 failed `M1.evidence_fidelity`. The attempt 01 session header records 7/7.
- The agent's own summary said the handoff was missing a field. The transcript does not show that, so trust the file contents, not the summary.
- Do not hand-edit. Regenerate from the source, add `decision` from `decide()`, and check every field the spec requires.
- Do not carry over example records (R12, R14, R15) from notes. The source record is whatever `source.json` contains.
