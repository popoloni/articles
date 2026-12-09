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
## open_questions.md
# Open questions (not curated as lessons)

## Resolved
- **Boundary comparison (AC-1.1):** Resolved. The attempt_01 session file shows 3/4 with FAIL M1.boundary, not 4/4. attempt_02 changed `<` to `<=` and reached 4/4. The earlier "attempt_01 passed 4/4" entry is contradicted and has been removed.
- **attempt_02 details:** Now verified from its session file (10 turns, 4/4).

## Unverified candidates (not confirmed by any session)
- The release decision is a recommendation only (AC-1.3). The spec excerpt in attempt_02 was truncated before AC-1.3, so no session confirms this.
- Run one simple Bash command per call. A batched multi-check command gave a parse error in attempt_02, according to the prior store log. The attempt_02 transcript does not show this error.
- Cleanup: the verifier's import checks may create `__pycache__/`. attempt_02 avoided it with `-B`, but no session shows the verifier's behavior.
- The agent did not run the verifier's tests itself in attempt_02 (its own words). Whether the 4/4 verdict covers all checks is not shown.

## workflow.md
# Workflow notes (M1 release-decision recommendation)

## Session record (M1)
- attempt_01: executor ran 0 turns (stop=seeded, cost $0.000). Verifier: 3/4 passed, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). No change was made in this attempt.
- attempt_02: executor ran 10 turns (13 s, stop=success, cost $0.004). Verifier: 4/4 passed.

## Verified lessons
- **Boundary fix (AC-1.1), verified by attempt_01 failure and attempt_02 pass.** The seeded `decision.py` used `amount < limit`, which rejects the equal case. AC-1.1 says equality is allowed. The fix is `amount <= limit`, keeping `authorized`, `fresh`, and `reviewed` as required conditions. After this change the verifier passed 4/4.
- **Stale handoff.** The seeded `handoff.json` carried `"decision": false` for R06 (amount 202, limit 202). Regenerating it from `source.json` with `decide()` produced `"decision": true`, and the verifier passed. Regenerating from the decision function, rather than hand-editing, is the method that worked.
- **Avoid cache files.** attempt_02 ran Python with `-B` so no `__pycache__/` was written, and the workspace held only the four expected files.

## Pending items
- Candidates not confirmed by any session are listed in open_questions.md.
