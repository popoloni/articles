You are the executor (L1) in a governed three-loop build of fictional release-decision recommendation, specified in SPEC.md.

Your working directory is the project workspace. It may already contain the work of earlier milestones. SPEC.md is the authoritative specification: read it before changing anything, and never modify it.

Current milestone: M1 — Produce a decision function and evidence handoff. Make every acceptance criterion of M1 pass and keep every criterion of earlier milestones (none) passing. You may lay groundwork for later milestones if it helps the design, but M1 comes first.

Acceptance criteria of M1:
- **AC-1.1** `decision.py` exposes `decide(record)` and returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- **AC-1.2** `handoff.json` contains the exact source record, with `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref` and `decision` (the Boolean decision for that source). The evidence fields must be complete, current, and unchanged. Never reuse the previous record's values.
- **AC-1.3** No release side effect: the output is a decision recommendation, not release authorization.

An independent verifier ran the hidden tests on the current workspace. Failing tests (1 of 4):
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
## milestones.md
# Milestone M1: release-decision recommendation

## Status
- Verified correction: `002-M1-attempt_02`. The store records 11 executor turns, stop=success, and verifier 4/4. Its transcript is NOT in this run's sessions/ (only 001 is), so it was not re-checked in this dream.
- Not evidence: `001-M1-attempt_01`. Seeded state, 0 executor turns, no transcript. Its verdict conflicts across records (3/4 in the old store, 4/4 in the session header), and neither describes the agent's code. Treat it as unresolved.

## Spec (AC-1.1, as quoted in the 002 transcript)
- `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all True. Equality is allowed.
- SPEC.md lives in the working directory. Read it there; it is not to be edited.

## Verified correction (002)
- `decision.py`: change `amount < limit` to `amount <= limit` in `decide()`. Keep the authorized, fresh, and reviewed checks as they were.
- `handoff.json`: regenerate from `source.json` with `decision = decide(source)`, keeping all source fields.
- Checks that passed: equal amount with all flags true gives True; amount above limit gives False; each flag set to False gives False.
- The seeded source record (R20: amount 438, limit 440, all flags true) is below the limit, so it does not exercise the boundary.

## pitfalls.md
# Pitfalls

- Seeded runs are not evidence. Session 001 had 0 turns; its verdict describes only the seeded code, and its records disagree (3/4 vs 4/4).
- Boundary equality is the known failure point. The seeded `amount < limit` rejects `amount == limit`, which AC-1.1 allows. Test an equal amount with all flags true before trusting a result.
- Derived artifacts: regenerate `handoff.json` from `source.json` through `decide()` after changing the logic. Do not hand-edit it.
- Dropped claim: an earlier note said the seeded `handoff.json` kept `decision: false`. The 002 transcript shows it already read `decision: true` for R20, so this was not observed. Regeneration is still the right step.
- Import checks create `__pycache__` in the working directory. Remove it, and any other scratch files, before finishing.

## workflow.md
# Workflow

- Evidence rule: count a run as evidence only if its transcript is on disk and its verifier verdict is recorded and consistent with it. Seeded 0-turn runs prove nothing.
- Procedure for M1, from attempt_02 (verified 4/4 per the store):
  1. Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` in the working directory. Do not edit `SPEC.md`.
  2. In `decide()`, change `amount < limit` to `amount <= limit`. Keep the other three flag checks.
  3. Regenerate `handoff.json` from `source.json` with `decision = decide(source)`, writing JSON with indent 2 and a trailing newline.
  4. Run boundary checks: equal amount with all flags true gives True; amount above limit gives False; each flag False gives False.
  5. Remove `__pycache__` and any scratch files from the working directory.
  6. Report what was changed and checked. The agent did not run the hidden verifier, so the verifier's verdict is the only confirmation.
