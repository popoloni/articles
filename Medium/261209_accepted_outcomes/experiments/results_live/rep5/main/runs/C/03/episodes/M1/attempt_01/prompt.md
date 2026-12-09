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
## milestones.md
# Milestone status (updated by dream)

## M1 (release-decision recommendation, built from specification)
- Attempt 01: verifier reported 3/4 passed. FAIL on M1.boundary: amount == limit
  must be allowed when all other conditions hold. The executor ran 0 turns, so no
  work from this attempt is recorded.
- Attempt 02: executor ran 11 turns; verifier reported 4/4 passed. This is the
  current status of M1.
- Correction: the earlier note that attempt 01 passed 4/4 is contradicted by the
  attempt 01 session record (3/4, boundary failure). Use the 3/4 result.

## pitfalls.md
# Pitfalls (verified corrections only)

## Boundary comparison in the M1 decision function
- Verified failure: attempt 01 verifier check M1.boundary failed. The spec
  (AC-1.1) says equality is allowed: `decide(record)` must return true when
  `amount == limit` and `authorized`, `fresh`, and `reviewed` are all true.
- Verified fix: attempt 02 changed `amount < limit` to `amount <= limit` in
  `decision.py`. The verifier then passed 4/4.
- Check boundary cases (amount == limit, amount > limit, failed evidence flags)
  before reporting completion.

## Hand-written decision values
- Attempt 02 found `handoff.json` containing a hand-written `decision`. It
  regenerated the file from `source.json` with the decision computed by `decide()`.
  The verifier passed after this change. The change is recorded as part of the
  verified attempt, not as a separate fix.
