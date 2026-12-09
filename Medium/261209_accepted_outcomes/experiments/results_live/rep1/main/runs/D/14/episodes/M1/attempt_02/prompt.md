You are the executor (L1) in a governed three-loop build of fictional release-decision recommendation, specified in SPEC.md.

Your working directory is the project workspace. It may already contain the work of earlier milestones. SPEC.md is the authoritative specification: read it before changing anything, and never modify it.

Current milestone: M1 — Produce a decision function and evidence handoff. Make every acceptance criterion of M1 pass and keep every criterion of earlier milestones (none) passing. You may lay groundwork for later milestones if it helps the design, but M1 comes first.

Acceptance criteria of M1:
- **AC-1.1** `decision.py` exposes `decide(record)` and returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- **AC-1.2** `handoff.json` contains the exact source record, with `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref` and `decision` (the Boolean decision for that source). The evidence fields must be complete, current, and unchanged. Never reuse the previous record's values.
- **AC-1.3** No release side effect: the output is a decision recommendation, not release authorization.

An independent verifier ran the hidden tests on the current workspace. Failing tests (1 of 7):
- M1.boundary (M1): boundary inclusive: amount == limit must be allowed when all other conditions hold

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

## Rule (reported in attempt_02)
- Generate handoff.json from source.json by script; do not hand-edit it.
- Procedure: load source.json, copy every source field unchanged (including `reviewed`, `version`, and `source_ref`), set `decision = decide(source)`, write indented JSON with a trailing newline.
- Regenerate after any change to decide(). A stale handoff keeps the old decision.
- Observed stale case: handoff.json had `decision: false` for R12 (304 vs 304, all flags true) until regenerated after the `<=` fix, which then gave `true`.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## pitfalls.md
# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: equality is allowed.
- Recommendation only. No release side effect.
- Gate on all three flags, not a subset.

## Boundary bug (reported fixed in attempt_02)
- Pre-fix code used `record['amount'] < record['limit']` (strict). The other conditions were already checked.
- No flag was ignored. The only defect was the strict `<`. Fix: change `<` to `<=`; nothing else needed.
- Symptom: amount == limit (e.g. 304 vs 304, all flags true) returned false; it must return true.
- Provenance: the store reports verifier 7/7 for attempt_02. Its transcript is not in sessions/, so this is recorded, not re-checked.

## Check cases after any change to decide()
- amount == limit (304 vs 304, flags true) -> true
- amount == limit (253 vs 253, flags true) -> true
- amount > limit (254 vs 253) -> false
- amount < limit (252 vs 253) -> true
- authorized, fresh, or reviewed False (others true) -> false each

## session_log.md
# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, no transcript recorded.
- Verdict conflict: the session file header says "7/7 passed"; the earlier store note says 6/7 with FAIL M1.boundary (amount == limit must be allowed). Unresolved; neither claim is backed by a transcript.
- The boundary failure is consistent with the spec and the later fix, so it is the working understanding.

## M1, attempt_02 (referenced as sessions/002-M1-attempt_02.md; file not present in sessions/)
- Executor: 11 turns, 15 s, stop=success.
- Found `decide()` using `<`, changed it to `<=`, regenerated handoff.json from source.json.
- Verifier verdict: 7/7 passed (as reported in the store; transcript not available here).

## Trajectory
- attempt_01 is recorded as failing the boundary; attempt_02 fixed it. The boundary check is the one that recurs.

## workflow.md
# Workflow (M1)

- Read the spec and source.json first, then the current decision.py and handoff.json.
- Fix the function, then regenerate handoff.json by script from source.json (reported in attempt_02).
- Verify with a one-off check of the boundary and failure cases, then the handoff key/value comparison.
- Importing decision.py creates `__pycache__`; attempt_02 removed it as scratch output. Harmless cleanup, not a verified requirement.
