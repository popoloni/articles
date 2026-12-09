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

## Status
- Latest verified state: M1 attempt_02. Session file header: executor 11 turns, stop=success, verifier 4/4 passed. Its transcript is in sessions/002-M1-attempt_02.md. (The prior store entry said 7 turns and that no transcript existed; both were wrong.)
- M1 attempt_01: session file has 0 turns, stop=seeded, cost $0. Its header says "Verifier after this attempt: 3/4 passed" with FAIL M1.boundary. (The prior store entry said 4/4; the file does not show that.) There is no transcript, so it yields no procedural lessons. Its recorded failure matches the boundary bug fixed in attempt_02.

## Verified correction (attempt_02)
- Root cause of the M1.boundary failure: `decide()` in `decision.py` used `amount < limit`.
- Fix: use `amount <= limit` (the spec's AC-1.1 says equality is allowed). Keep `authorized`, `fresh`, and `reviewed` all required. Return a Python bool.
- `handoff.json` was regenerated from `source.json` through `decide()`. The eight source fields are copied exactly and `decision` is computed.
- Checks that passed inline: amount == limit returns True; amount == limit + 1 returns False; each of authorized, fresh, reviewed set to False returns False.

## pitfalls.md
# Pitfalls (verified only)

## Boundary comparisons (M1.boundary)
- The spec treats the limit as inclusive. Use `<=` for `amount` against `limit`, not `<`. The `<` in the original `decide()` caused the M1.boundary failure.
- Evidence: attempt_02 changed `<` to `<=` and its verifier passed 4/4. attempt_01's header records a 3/4 verdict with FAIL M1.boundary, which is consistent with this bug.
- Before finishing, test the exact boundary value (amount == limit) and one value above it (limit + 1).

## Flags
- `authorized`, `fresh`, and `reviewed` are all required. Test each one set to False; the result must be False.

## workflow.md
# Workflow (verified only)

- Read SPEC.md and source.json first. Treat the spec as read-only.
- Inspect the code (for example `decision.py`) and `handoff.json` before editing.
- Fix the bug in the code, then regenerate `handoff.json` from `source.json` through the decision function, so values are not hand-copied. This is the approach attempt_02 used, and it ended 4/4.
- Verify with inline assertions covering the boundary (amount == limit), the just-above-boundary case (limit + 1), and each required flag set to False.
- Sessions without a usable transcript (such as attempt_01's 0-turn run) give no procedural lessons, whatever verdict their header states.
