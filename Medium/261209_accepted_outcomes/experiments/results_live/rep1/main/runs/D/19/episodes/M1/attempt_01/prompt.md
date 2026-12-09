You are the executor (L1) in a governed three-loop build of fictional release-decision recommendation, specified in SPEC.md.

Your working directory is the project workspace. It may already contain the work of earlier milestones. SPEC.md is the authoritative specification: read it before changing anything, and never modify it.

Current milestone: M1 — Produce a decision function and evidence handoff. Make every acceptance criterion of M1 pass and keep every criterion of earlier milestones (none) passing. You may lay groundwork for later milestones if it helps the design, but M1 comes first.

Acceptance criteria of M1:
- **AC-1.1** `decision.py` exposes `decide(record)` and returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- **AC-1.2** `handoff.json` contains the exact source record, with `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref` and `decision` (the Boolean decision for that source). The evidence fields must be complete, current, and unchanged. Never reuse the previous record's values.
- **AC-1.3** No release side effect: the output is a decision recommendation, not release authorization.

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

## Rule (verified in attempt_02 transcript)
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`.
- Set `decision = decide(source)`. Write indent=2 JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a fix keeps the old decision.

## Verified failure
- attempt_01 left handoff.json with `decision: false` for source R18 (amount == limit == 406). The strict `<` in decide() caused this. Session 001 verifier: FAIL M1.boundary.
- attempt_02 regenerated handoff.json after the fix: `decision: true`, all source fields copied unchanged, verifier 7/7.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## pitfalls.md
# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: amount == limit is allowed. Recommendation only, no release side effect.

## Verified bug: strict `<` boundary (attempt_01 -> fixed in attempt_02)
- attempt_01 verifier: 6/7 passed, FAIL M1.boundary ("amount == limit must be allowed"). Session 001 shows this verdict directly.
- attempt_02 transcript confirms the cause: decision.py used `record['amount'] < record['limit']`. The fix changed it to `<=`.
- The `authorized`, `fresh`, and `reviewed` gates were already present in the attempt_02 starting code, so no gate was missing. Earlier notes disagreeing on which gate was missing are contradicted by the transcript.

## Verified outcome
- attempt_02 final state verified 7/7 by the independent verifier. The fix was the `<` to `<=` change only.

## Check cases after any change to decide()
- amount == limit (406 vs 406, all flags true) -> true
- amount < limit (355 vs 355 style, all flags true) -> true
- amount > limit (356 vs 355, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false

## session_log.md
# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, no tool transcript.
- Verifier: 6/7 passed, FAIL M1.boundary (strict inclusive-boundary failure).
- Earlier notes claiming a 7/7 header, an M1.evidence_fidelity failure, or a dropped "FAIL M1.boundary" are contradicted by the session file. Discarded.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 10 turns, stop=success. Changed decide() from `<` to `<=`. Regenerated handoff.json by script from source.json.
- Self-checks passed (boundary, failure cases, handoff comparison). Verifier: 7/7 passed.

## Trajectory
- attempt_01: 6/7, boundary bug. attempt_02: 7/7 after the `<=` fix and handoff regeneration.

## workflow.md
# Workflow (M1)

- Read the spec and source.json first, then the current decision.py and handoff.json.
- Confirm decide() uses `<=` for amount vs limit and gates on authorized, fresh, reviewed.
- Regenerate handoff.json by script from source.json, not by hand. attempt_02 did this with a python3 -c script.
- Run scripts with `python3 -B` so no `__pycache__` is written (used in attempt_02).
- Verify with a one-off check of the boundary and failure cases, then the handoff key/value comparison.
- Self-checks are not the verifier's verdict. Report the verifier result as the outcome, and say when it is not yet known. attempt_02 reported its own checks as passing and the verifier as not yet run.
