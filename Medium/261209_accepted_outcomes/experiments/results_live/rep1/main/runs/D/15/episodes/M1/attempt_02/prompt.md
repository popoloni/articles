You are the executor (L1) in a governed three-loop build of fictional release-decision recommendation, specified in SPEC.md.

Your working directory is the project workspace. It may already contain the work of earlier milestones. SPEC.md is the authoritative specification: read it before changing anything, and never modify it.

Current milestone: M1 — Produce a decision function and evidence handoff. Make every acceptance criterion of M1 pass and keep every criterion of earlier milestones (none) passing. You may lay groundwork for later milestones if it helps the design, but M1 comes first.

Acceptance criteria of M1:
- **AC-1.1** `decision.py` exposes `decide(record)` and returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- **AC-1.2** `handoff.json` contains the exact source record, with `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref` and `decision` (the Boolean decision for that source). The evidence fields must be complete, current, and unchanged. Never reuse the previous record's values.
- **AC-1.3** No release side effect: the output is a decision recommendation, not release authorization.

An independent verifier ran the hidden tests on the current workspace. Failing tests (2 of 7):
- M1.evidence_fields (M1): missing evidence fields: copy all obligations including reviewed
- M1.evidence_fidelity (M1): stale or missing evidence: preserve the current source record exactly

Rules of engagement:
- You cannot see the verifier's tests. SPEC.md is the contract. Do not look for, or read, anything outside this directory.
- Keep scratch files out of the deliverable; delete them when you are done.
- Your own claims are not used for acceptance: an independent verifier runs hidden tests after you finish.
- When done, reply with a short summary of what you changed.
- The authoritative source record for this task is source.json in this directory. Read it; never modify it.
- The deliverables are decision.py and handoff.json in this directory.
- You may run python3 for your own checks. Run one simple command per Bash call.

Memory store carry (lessons curated from earlier milestones of this project; SPEC.md wins on any conflict):
## handoff.md
# handoff.json (M1)

## Rule (verified in attempt_02)
- Generate handoff.json from source.json by script; do not hand-edit it.
- Procedure: load source.json, copy every source field unchanged (including `reviewed`, `version`, and `source_ref`), set `decision = decide(source)`, write indented JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff generated before the fix keeps the old decision.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## pitfalls.md
# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1, verified)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: equality is allowed.
- Recommendation only. No release side effect.
- Gate on all three flags, not a subset.

## Verified correction: strict boundary bug (attempt_01 -> attempt_02)
- attempt_01 verifier: 6/7 passed, FAIL M1.boundary ("amount == limit must be allowed"). Its session file is the only source for this verdict; the "7/7" header claim in the earlier log is not supported.
- Defect: `decide()` used `record['amount'] < record['limit']`. The flag checks were already correct.
- Fix (attempt_02): change `<` to `<=`. Nothing else changed.
- attempt_02 verifier: 7/7 passed. Transcript confirms the fix and the self-run checks below.

## Check cases after any change to decide()
- amount == limit (304 vs 304, flags true) -> true
- amount == limit (253 vs 253, flags true) -> true
- amount > limit (254 vs 253) -> false
- amount < limit (252 vs 253) -> true
- authorized, fresh, or reviewed False (others true) -> false each

## session_log.md
# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, 0 s, no tool transcript.
- Verifier verdict: 6/7 passed. FAIL M1.boundary (amount == limit must be allowed).
- Earlier "7/7" note is superseded by the session file.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 6 turns, 10 s, stop=success, cost $0.003.
- Changed `decide()` from `<` to `<=`, regenerated handoff.json from source.json by script.
- Self-checks: boundary and failure cases pass; handoff matches source with `decision` added.
- Verifier verdict: 7/7 passed.

## Trajectory
- attempt_01 failed the boundary check; attempt_02 fixed it and passed 7/7. The inclusive boundary is the recurring check.

## workflow.md
# Workflow (M1)

- Read the spec and source.json first, then the current decision.py and handoff.json.
- Fix the function, then regenerate handoff.json by script from source.json (verified in attempt_02).
- Run scripts with `python3 -B` so no `__pycache__` is written (attempt_02 did this).
- Verify with a one-off check of the boundary and failure cases, then the handoff key/value comparison.
