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

- Workspace root holds SPEC.md (read-only), source.json, decision.py, and handoff.json. Use paths relative to the workspace root.
- Source values change per attempt. Read source.json every time; never reuse values from notes. Seen: attempt_02 used id R22, amount 473, limit 474, authorized/fresh/reviewed true, version 4, source_ref EVID-22-v4 (sessions/002-M1-attempt_02.md).
- `decision.py` exposes `decide(record)` returning a Boolean.
- AC-1.1 (SPEC text quoted in sessions/002-M1-attempt_02.md): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- `handoff.json` holds the eight source fields plus `decision` (nine keys).
- AC-1.3 (no release side effect) is unconfirmed; the spec text shown in the transcript was truncated.

## dream_log.md
# Dream log

## Sources reviewed
- input_store/: codebase.md, pitfalls.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: 0 turns (seeded), verifier 6/7, FAIL M1.evidence_fidelity only.
- sessions/002-M1-attempt_02.md: 10 turns, success, verifier 7/7. Before-state: decide() missed `fresh`; handoff.json had version 3 vs source version 4.

## Corrections applied
- attempt_01 verdict restored to 6/7 with only M1.evidence_fidelity failing. The 5/7 verdict and M1.evidence_fields failure have no support in session 001.
- Codebase values corrected: attempt_02 used R22, 473, 474, version 4, EVID-22-v4 (not R21/457).
- Pitfalls corrected: the `fresh` omission and the stale version were both in attempt_02's before-state, so earlier removal was wrong. `reviewed` was not missing from handoff.json.
- workflow.md: attempt_02 used `ls -la`, not Glob.
- Boundary lesson stays removed: no session records an M1.boundary verdict.

## Open gaps
- AC-1.3 (no release side effect) is unconfirmed; spec text was truncated.
- The hidden verifier's detailed checks are not visible; only verdicts are known. The 6/7 to 7/7 change is recorded but its exact cause is not isolated.

## pitfalls.md
# Pitfalls (verified corrections only)

## Handoff must mirror source.json exactly (verified)
- sessions/001-M1-attempt_01.md: verifier 6/7 after a seeded attempt with 0 turns. The only recorded failure is M1.evidence_fidelity ("preserve the current source record exactly").
- sessions/002-M1-attempt_02.md, before-state: `handoff.json` carried `version: 3` while source.json had `version: 4`. Attempt_02 regenerated handoff.json from source.json and the verifier recorded 7/7.
- Lesson: copy every source field into handoff.json from the current source.json, including version and source_ref. Do not carry values over from earlier attempts.

## decide() must check all of AC-1.1 (verified)
- sessions/002-M1-attempt_02.md, before-state: `decide()` checked `amount <= limit`, `authorized`, and `reviewed`, but omitted `fresh`. Attempt_02 added `fresh`; the verifier then recorded 7/7.
- Lesson: decide() must test amount <= limit and all of authorized, fresh, reviewed.

## Not supported (removed)
- Attempt_01 verdict of 5/7 with M1.evidence_fields failure: session 001 records 6/7 with only M1.evidence_fidelity failing.
- Claims that `reviewed` was missing from handoff.json: the attempt_02 before-state already contains `reviewed`.
- Boundary (`<` vs `<=`) failure: no session records an M1.boundary verdict.
- A `python3 -I` import failure: attempt_02's local check ran under `-I -B` and printed True.

## workflow.md
# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Pattern from sessions/002-M1-attempt_02.md (verifier 7/7; prior attempt_01 was 6/7 with M1.evidence_fidelity failing):
  1. Make decide() check amount <= limit and all of authorized, fresh, reviewed.
  2. Regenerate handoff.json from source.json so it holds all eight source fields exactly plus `decision`.
  3. Run a local check comparing decide(source) to handoff.json: field equality, key set, and each of authorized/fresh/reviewed set false yields false.
- Attempt_02's local checks all printed True (fields_equal, keys_ok, decision_matches, eq_allowed, and the false-blocks cases).
- Run local Python with `-I -B` so no __pycache__ is written into the workspace.
- Attempt_02 inspected the workspace with `ls -la` only.
- Report only the local checks actually run. The hidden verifier is separate; report only its recorded verdict. Its detailed checks are not visible.
