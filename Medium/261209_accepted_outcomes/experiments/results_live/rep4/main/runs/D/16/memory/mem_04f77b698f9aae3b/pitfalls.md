# Pitfalls (corrections backed by session evidence)

## `decide(record)` must require authorized, fresh and reviewed (spec AC-1.1)

- Verified defect (attempt 02 transcript): the pre-fix `decide` omitted `fresh`. Attempt 02 fixed it, and the verifier then reported 7/7.
- Correct rule: return true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true.
- Boundary checks run in attempt 02: amount equal to limit gives true; amount one over limit gives false; `fresh`, `reviewed` or `authorized` set false each gives false.
- Not supported by the session files: the earlier claim that a `reviewed` omission caused the attempt 01 failures. The attempt 01 session has no transcript, so its cause is unknown.

## Handoff must match the source record exactly; regenerate it

- Attempt 01's verifier failed `M1.evidence_fidelity`: the evidence was stale or missing. Attempt 02 passed that check after regenerating `handoff.json` from `source.json`.
- The pre-fix handoff in attempt 02 had `version` 2 against the source's 3. Its other fields already matched the source.
- The agent's own summary said the handoff was missing a field. The transcript does not show that, so trust the file contents, not the summary.
- Do not hand-edit. Regenerate from the source, add `decision` from `decide()`, and check that all nine fields match.
- Do not carry over example records (R12, R14, R15) from notes. The source record is whatever `source.json` contains.
