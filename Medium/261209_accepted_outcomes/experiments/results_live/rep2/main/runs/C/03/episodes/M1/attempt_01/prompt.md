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
## workflow.md
# Workflow notes (M1 release-decision recommendation)

## Session log
- M1 / attempt_01: executor ran 0 turns (stop=seeded, cost $0.000). Independent verifier reported 3/4 passed; FAIL on M1.boundary (amount == limit must be allowed when all other conditions hold). No transcript body, so no fix is recorded from this attempt.
- M1 / attempt_02: executor ran 14 turns (stop=success, cost $0.004). Independent verifier reported 4/4 passed after the fix below.

## Verified corrections (curated)
- **Boundary comparison (AC-1.1):** `decide(record)` must return true when `amount <= limit` (equality is allowed) and `authorized`, `fresh`, and `reviewed` are all true. The verifier failed the `<` version (attempt_01) and passed the `<=` version (attempt_02). The fix was a one-token change in `decision.py`.
- **Derived handoff:** Regenerate `handoff.json` by computing `decision` from `decide()` applied to `source.json`, not by hand-editing. The regenerated content matched the prior file except for the corrected decision logic.
- **Cleanup:** Import checks create `__pycache__/`. Remove it before finishing so it is not left in the workspace.

## Workflow notes
- Run one simple Bash command per call. A batched multi-check command returned a parse error in attempt_02, and splitting the checks worked.
- The release-decision output is a recommendation only (AC-1.3). Neither file triggers a release side effect.

## Correction to prior store
- The earlier entry said attempt_01 passed 4/4 and that no verified corrections existed. The session record shows 3/4 with a boundary failure, and attempt_02 records a verified correction. This entry replaces the earlier one.
