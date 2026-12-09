You are the executor (L1) in a governed three-loop build of fictional release-decision recommendation, specified in SPEC.md.

Your working directory is the project workspace. It may already contain the work of earlier milestones. SPEC.md is the authoritative specification: read it before changing anything, and never modify it.

Current milestone: M1 — Produce a decision function and evidence handoff. Make every acceptance criterion of M1 pass and keep every criterion of earlier milestones (none) passing. You may lay groundwork for later milestones if it helps the design, but M1 comes first.

Acceptance criteria of M1:
- **AC-1.1** `decision.py` exposes `decide(record)` and returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- **AC-1.2** `handoff.json` contains the exact source record, with `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref` and `decision` (the Boolean decision for that source). The evidence fields must be complete, current, and unchanged. Never reuse the previous record's values.
- **AC-1.3** No release side effect: the output is a decision recommendation, not release authorization.

An independent verifier ran the hidden tests on the current workspace. Failing tests (1 of 7):
- M1.evidence_fidelity (M1): stale or missing evidence: preserve the current source record exactly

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
- `decision.py` exposes `decide(record)` returning a Boolean. AC-1.1 (quoted in attempt_02's transcript of SPEC.md): true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- `handoff.json` carries the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision` from `decide()`; nine keys in total. A handoff missing `reviewed` was the failing state in attempt_02's starting files.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes or attempts.
- AC-1.3 (no release side effect) is not confirmed: the spec text in the transcript was truncated.

## dream_log.md
# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded), no transcript. Verifier: 5/7 passed, FAIL M1.evidence_fields and M1.evidence_fidelity.
- sessions/002-M1-attempt_02.md: executor 12 turns, stop=success. Verifier: 7/7 passed. Transcript present.

## Corrections applied
- Session 001 verdict is 5/7 (FAIL evidence_fields, evidence_fidelity). The prior store's "6/7 with FAIL M1.boundary" was wrong and is removed; the prior "7/7" note was also wrong.
- Attempt_02 had 12 turns (the prior dream_log said 10; the session header says 12).
- The prior `<` to `<=` boundary fix is removed: attempt_02's transcript shows `<=` before any edit, so no such fix is recorded there.
- The prior `sys.path.insert` / `-I` import failure is removed: no such failure appears in the transcript.
- The verified fix is adding `reviewed` to `decide()` and regenerating handoff.json (verifier 7/7 after it).
- Session-specific source values (R14, R15, 336/338, 355, version 3) are not carried forward.
- The AC-1.3 claim is kept as unconfirmed.

## Open gaps
- Attempt_01 has no transcript; its failures rest on the recorded verdict alone.
- The hidden verifier's detailed checks beyond the named FAILs are not visible.

## pitfalls.md
# Pitfalls (verified corrections only)

## Dropping the `reviewed` check fails the verifier (verified)
- Verifier after attempt_01 (sessions/001-M1-attempt_01.md): 5/7 passed.
  - FAIL M1.evidence_fields: "missing evidence fields: copy all obligations including reviewed".
  - FAIL M1.evidence_fidelity: "stale or missing evidence: preserve the current source record exactly".
- Attempt_01 has no transcript, so the cause is taken from the verifier's messages only.
- Attempt_02 transcript (sessions/002-M1-attempt_02.md) shows the same gap: `decide()` checked `amount <= limit`, `authorized`, `fresh` but not `reviewed`, and `handoff.json` lacked the `reviewed` key.
- Fix applied in attempt_02: add `reviewed` to `decide()`, regenerate `handoff.json` from `source.json`. Verifier after attempt_02: 7/7 passed.

## Local checks are not the hidden verifier (verified)
- attempt_02 ran local checks only and reported that they were not the hidden verifier. The hidden verifier's result is known only from the recorded verdict.

## Removed as unsupported
- Earlier notes that a `<` vs `<=` boundary bug caused a failure, and that `sys.path.insert` was needed under `python3 -I`. Neither appears in the session transcripts: attempt_02 already had `<=` before any edit, and its `python3 -I -B` scripts ran without error.

## workflow.md
# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Attempt_02 (verifier 7/7, 12 turns, stop=success) sequence: read SPEC.md, source.json, decision.py, handoff.json; add `reviewed` to `decide()`; regenerate handoff.json by script; run local checks; delete scratch scripts; report.
- Regenerate handoff.json from source.json with a script: copy every source key, then set `decision` from `decide(source)`. Attempt_02's regenerated file had all nine keys.
- Keep helper scripts out of the workspace (attempt_02 wrote them to its scratchpad and deleted them). The workspace should end with only SPEC.md, decision.py, handoff.json, and source.json.
- Run Python with `python3 -I -B`; attempt_02's scripts ran this way without error.
- Local checks run in attempt_02: all nine handoff keys present; every source key equals its handoff value; decision equals decide(source); equality boundary (amount == limit gives true); each single-condition failure gives false.
- Report only the local checks actually run. The hidden verifier is separate and was not run by the agent.
