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

## Status: confirmed in attempt_02
- `002-M1-attempt_02`: transcript on disk, 10 executor turns, stop=success, verifier 4/4 passed.
- `001-M1-attempt_01`: 0 turns, no transcript, stop=seeded. Its recorded verifier result is 3/4, with FAIL M1.boundary ("amount == limit must be allowed"). The earlier note saying 4/4 was wrong. This verdict reflects seeded state only.

## Verified correction (from 002, verifier 4/4)
- `decision.py`: `decide(record)` must compare `amount <= limit`. The seeded code used `amount < limit`, so equality returned false. Changing it to `<=` fixed the boundary case.
- `authorized`, `fresh`, and `reviewed` must all be true; this was already correct and stayed unchanged.
- `handoff.json`: the seeded file carried `decision: false` from the bug. In 002 it was regenerated from `source.json` with `decision = decide(source)` (result true), and all source fields were kept.

## Spec facts (quoted by 002 from SPEC.md, AC-1.1)
- `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- The spec is in the agent's workspace. Read it there; do not edit it.

## pitfalls.md
# Pitfalls

- Seeded runs are not evidence. A 0-turn run with no transcript (session 001) says nothing about the implementation; its verdict reflects only seeded state.
- Boundary equality is the recurring failure point. The seeded `amount < limit` caused FAIL M1.boundary in 001; the verified fix in 002 was `amount <= limit`, and the verifier passed 4/4.
- Derived artifacts can carry a stale result. In 002, `handoff.json` kept `decision: false` from the buggy comparison. Fixing the source logic alone was not enough; the handoff had to be regenerated from the source record via `decide()`.
- Session 001's header in the old store said 4/4. The session file says 3/4. Trust the session file.

## workflow.md
# Workflow

- Evidence rule: treat a run as evidence only if its transcript is on disk and its verifier verdict is recorded. Attempt_01 (0 turns, no transcript) proves nothing about the implementation.
- Sequence that passed verification in 002 (verifier 4/4):
  1. Read `SPEC.md` and `source.json` in the working directory. Do not edit `SPEC.md`.
  2. Read `decision.py` and `handoff.json`.
  3. Change the limit comparison in `decide()` to `amount <= limit`, keeping the other three flag checks.
  4. Regenerate `handoff.json` from `source.json`, with `decision` set to `decide(source)`.
  5. Check the boundary cases: equal amount with all flags true gives true; amount above limit gives false; `authorized=False` at the boundary gives false.
  6. Confirm no scratch files were left in the working directory.
