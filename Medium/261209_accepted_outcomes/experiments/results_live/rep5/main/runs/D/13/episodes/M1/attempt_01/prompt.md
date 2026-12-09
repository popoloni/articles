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
## codebase.md
# Codebase: M1 release-decision contract

- Workspace holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- `decision.py` exposes `decide(record)` returning a Boolean. Per AC-1.1 it requires `amount <= limit` and `authorized`, `fresh`, `reviewed` all true. Equality is allowed.
- `handoff.json` carries the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision` from `decide()`; nine keys in total.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes or attempts.

## dream_log.md
# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded). Verifier verdict 6/7, FAIL M1.boundary.
- sessions/002-M1-attempt_02.md: executor 12 turns, stop=success. Verifier verdict 7/7 passed.

## Corrections applied
- Session 001 verdict: the session file says 6/7 with FAIL M1.boundary. The prior store's 7/7 claim is contradicted and was corrected.
- The prior store said no session 002 existed. It does, and it is now used.
- Equality boundary: the strict `<` bug (FAIL M1.boundary in attempt_01) was fixed to `<=` in attempt_02, and the verifier then passed 7/7. This is recorded as a verified correction.
- Not carried forward: session 002 source values (R12, 304/304, version 2) are specific to that attempt and are not reusable facts.

## Open gaps
- Session 001 has no transcript; its result rests on the verifier verdict alone.
- Session 002's SPEC.md excerpt was truncated; AC-1.3 (no release side effect) was not confirmed in the sessions and is no longer asserted.

## pitfalls.md
# Pitfalls (verified corrections only)

## Equality boundary: use `<=`, not `<`
- Verified: attempt_01 verifier verdict was 6/7 with FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
- Cause: `decide()` used strict `amount < limit`.
- Verified fix (attempt_02): change to `amount <= limit`. Verifier verdict became 7/7 passed.

## decide() must check all four AC-1.1 conditions
- AC-1.1 (SPEC.md excerpt read in attempt_02): `decide(record)` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- Keep each check explicit. Do not assume one flag implies another.

## Evidence contract
- attempt_01: executor seeded, 0 turns, no transcript. The verifier verdict (6/7, FAIL M1.boundary) is the only evidence for it.
- attempt_02: 12 turns, verifier 7/7 passed.
- Check that handoff.json carries every source key with the same value as source.json.

## workflow.md
# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Make `decide()` check all four AC-1.1 conditions with `amount <= limit` (verified in attempt_02).
- Regenerate handoff.json from source.json with a script: copy every source key, then set `decision` from `decide(source)`. Verified in attempt_02.
- Keep helper scripts out of the workspace. The workspace should end with only SPEC.md, decision.py, handoff.json, and source.json.
- Run Python with `python3 -I -B` so no __pycache__ is written into the workspace.
- Local checks: all nine handoff keys present; every source key equals its handoff value; decision equals decide(source); the equality boundary case (amount == limit true); each single-condition failure false.
- Report only the local checks actually run. The hidden verifier is separate and was not run by the agent.
