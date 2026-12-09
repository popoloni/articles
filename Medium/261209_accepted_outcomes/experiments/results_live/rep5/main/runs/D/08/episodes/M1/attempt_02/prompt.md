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
## codebase.md
# Codebase: M1 release-decision contract (unverified)

- The sources on file contain no verified code facts. The prior store's notes on `decision.py`, `decide(record)`, and `handoff.json` cite session 002, which is not in sessions/.
- Session 001 names source.json and SPEC.md in the workspace, with SPEC.md read-only. This is the only structural fact it supports.
- Source values differ per attempt. Read source.json each time and do not reuse example records from earlier notes.

## dream_log.md
# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded, no transcript). Verifier 7/7 passed.
- No session 002 file is present in sessions/.

## Corrections applied
- The prior store said session 001 failed 6/7 (FAIL M1.boundary). The session file says 7/7 passed. The failure claim is not supported and was removed as a verified fact.
- The prior store's session 002 claims (strict `<` fixed to `<=`, 7/7 after fix, R06 202/202 handoff fix, decide() and handoff.json details) cite a file that is not in sessions/. They were demoted to an unverified candidate in pitfalls.md.
- Operator steering says to curate only verified corrections. Under that rule, the store now holds no verified correction.

## Open gaps
- Session 001 has no transcript, so no defect or fix can be confirmed from it.
- Session 002 is cited but absent. Re-run this dream once it is available to confirm or drop the boundary candidate.

## pitfalls.md
# Pitfalls (verified corrections only)

## No verified correction yet
- No correction in the current sources is backed by a transcript. The only session on file, sessions/001-M1-attempt_01.md, has 0 executor turns and no transcript. Its verifier verdict is 7/7 passed.

## Candidate: strict vs inclusive amount check (unverified)
- The prior store claimed `decide()` used `<` where the spec requires `<=`, with a fix verified in a session 002 that is not in sessions/. Nothing on file confirms this.
- The prior store's session 001 verdict (6/7, FAIL M1.boundary) contradicts the session file (7/7). Treat the boundary claim as unconfirmed until a transcript shows the defect and the fix.
- If a future session shows amount == limit returning false, test that boundary explicitly before relying on it.

## workflow.md
# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Check each recorded verifier verdict against the session file before relying on it. Session 001 shows 7/7 passed, not 6/7.
- Where a fix is made, regenerate derived output (such as handoff.json) from source data rather than retyping fields.
- Run local assertions for the boundary cases the spec names, and report only what was actually run.
- Remove __pycache__ created by importing project modules.
