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
# Milestone M1 (release-decision recommendation)

## Verified status (from session files on disk)
- Session `001-M1-attempt_01`: executor 0 turns, stop=seeded, no transcript. Verifier verdict 3/4, FAIL M1.boundary ("amount == limit must be allowed"). The earlier store line saying 4/4 was wrong.
- Session `002-M1-attempt_02`: executor 10 turns, stop=success. Verifier verdict 4/4 passed.
- Net: M1 passes after attempt_02. The code change that made it pass is recorded in pitfalls.md.

## Spec facts (AC-1.1, as quoted in session 002's SPEC.md read)
- `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- The spec file lives in the agent's workspace. Read it there; do not edit it.

## Dropped store claims
- "R12 stale decision: false, amount 304 = limit 304" appears in no session file. Not carried forward.
- "Session 002 had 11 turns" conflicts with the file (10 turns). The file's count is used.

## pitfalls.md
# Pitfalls

- Limit comparison (verified correction): the prior `decision.py` used `amount < record['limit']`. Verifier 3/4 failed M1.boundary on equal amounts. Attempt_02 changed it to `amount <= record['limit']` and the verifier passed 4/4. Keep equality allowed.
- Handoff consistency: attempt_02 regenerated `handoff.json` from `source.json` via `decide(source)` rather than reusing old values. The verified R14 case (336 <= 338, all flags true) gave `decision: true`. Recompute `decision` from the function each time.
- A 0-turn, seeded run with no transcript (session 001) is not evidence of implementation. Its verdict is a seeded-state check only.
- Local checks are not the verifier's hidden tests. Attempt_02 ran its own boundary checks and stated the hidden verifier was still to run; the verifier's own verdict is the signal.

## workflow.md
# Workflow

- Start by reading `SPEC.md`, `source.json`, and any existing `decision.py` and `handoff.json` in the workspace. Compare the existing code against the spec's inclusive/exclusive wording before changing anything.
- Check each function against the spec's boundary cases by running it directly: equal amount, amount over the limit, and each false flag.
- Regenerate `handoff.json` from `source.json` and `decide(source)`. Before finishing, confirm the source fields match the handoff and that `decision` equals `decide(source)`.
- Import with `python3 -B` (or remove `__pycache__` afterwards) so no cache files are left in the workspace.
- Treat a run as evidence only if its transcript is on disk and the verifier verdict is recorded. Attempt_01 (0 turns, no transcript) proves nothing about the implementation.
