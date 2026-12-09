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
- `decision.py` exposes `decide(record)` returning a Boolean. Per AC-1.1 it requires `amount <= limit` and `authorized`, `fresh`, `reviewed`. It is a pure function with no release side effect (AC-1.3).
- `handoff.json` carries the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision` from `decide()`.
- Source values change per attempt. Read source.json each time; do not reuse values from earlier notes.
- Attempt_02 source (for reference only): id R10, amount 269, limit 270, all flags true, version 2, source_ref EVID-10-v2.

## dream_log.md
# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded). Verifier 6/7 passed; FAIL M1.evidence_fidelity.
- sessions/002-M1-attempt_02.md: executor 12 turns. Verifier 7/7 passed.

## Corrections applied
- Session 001 verdict: the session file says 6/7 with one FAIL (M1.evidence_fidelity). The prior store's 5/7 and FAIL M1.evidence_fields have no session source; removed.
- Session 002 fix: the transcript shows decide() was missing `fresh`, not `reviewed`. Corrected in pitfalls and codebase.
- Session 002 source: the transcript shows R10, 269/270, version 2, EVID-10-v2. The prior store's R09 and 253/253 values have no session source; replaced.
- Workflow turn count corrected from 10 to 12 per the session header.

## Open gaps
- Session 001 has no transcript, so its failure is confirmed by the verifier verdict only.
- Session 002 transcript is shortened; its verdict comes from the session header.

## pitfalls.md
# Pitfalls (verified corrections only)

## Verified: decide() must check all four AC-1.1 conditions (M1.evidence)
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true.
- Session 001 (attempt_01): verifier 6/7 passed. Only FAIL: M1.evidence_fidelity ("preserve the current source record exactly"). Executor ran 0 turns, so the verdict is the only evidence.
- Session 002 (attempt_02): transcript shows decide() omitted `fresh` (it checked amount, authorized, reviewed), and handoff.json was stale (version 1, no `fresh`). Both were fixed; verifier after that attempt: 7/7 passed.
- Pattern: the failures were in the evidence contract, not the arithmetic. Check that handoff.json carries every source key with the same value as source.json.

## Equality boundary
- AC-1.1 allows `amount == limit`. A local check in session 002 returned True for amount == limit with all flags true, and False for amount = limit + 1.

## workflow.md
# Workflow: M1 verification

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Fix decision.py first so it checks all four AC-1.1 conditions (amount <= limit, authorized, fresh, reviewed).
- Regenerate handoff.json from source.json with a script: copy every source key, then set `decision` from `decide(source)`. Attempt_02 did this in 12 turns and passed 7/7.
- Keep scratch scripts out of the workspace. After the work, the workspace should contain only SPEC.md, decision.py, handoff.json, and source.json.
- Local checks to run: all nine handoff keys present; every source key equals its handoff value; decision equals decide(source); the equality boundary case.
- Run Python with `python3 -I -B`; attempt_02 left no __pycache__ in the workspace.
- Report only the local checks actually run. The hidden verifier is separate and was not run by the agent.
