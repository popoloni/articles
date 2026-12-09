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
# Codebase: M1 release-decision contract (verified in sessions 001-002)

- `decision.py` exposes `decide(record)`, which returns a Boolean (verified: session 002).
- Rule per SPEC AC-1.1 (quoted in session 002): true only when `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- `handoff.json` holds all fields of source.json plus `"decision"` from `decide()` (verified: session 002).
- SPEC.md and source.json live in the workspace. SPEC.md is read-only.
- Source values differ per attempt. Session 002 used R06 (amount 202, limit 202). Read source.json each time; do not reuse example values.

## dream_log.md
# Dream log

## Sources reviewed
- input_store/: pitfalls.md, codebase.md, workflow.md, dream_log.md.
- sessions/001-M1-attempt_01.md: executor 0 turns (seeded, no transcript). Verifier 6/7; FAIL M1.boundary.
- sessions/002-M1-attempt_02.md: executor 10 turns, stop=success. Verifier 7/7 after fix.

## Corrections applied
- The prior store said session 001 was 7/7 with no defect. The session 001 file says 6/7 with FAIL M1.boundary. The prior store was wrong and is replaced.
- The prior store's "held" session 002 claims (decide() missing `fresh`; handoff.json stale `version` 0 vs 1; R04 167/168) are contradicted by the session 002 file: decide() already checks `fresh`, handoff.json already had version 1, and the record was R06 (202/202). Dropped.
- Session 002's fix (`<` to `<=`) is now curated as a verified correction in pitfalls.md.

## Open gaps
- Session 001 has no transcript, so its failure cause is inferred only from the check name and not confirmed.
- Two sessions only. The cross-session pattern is one boundary defect and its fix; it is not yet a confirmed recurring trend.

## pitfalls.md
# Pitfalls (verified corrections only)

## Boundary comparison in decide() (verified)
- Defect: `decide()` used `record['amount'] < record['limit']`, so amount == limit returned false.
- Evidence: sessions/002-M1-attempt_02.md, verifier 7/7 passed after the fix. Session 001 (sessions/001-M1-attempt_01.md) failed verifier check M1.boundary with the same description ("amount == limit must be allowed"), but has no transcript, so its cause is not confirmed.
- Correction: use `<=` for the amount check. SPEC AC-1.1 (quoted in session 002) says equality is allowed.
- Test the boundary explicitly: amount == limit must give true when the other flags are true.

## Stale handoff output (verified in session 002)
- handoff.json held `"decision": false` for R06 (amount 202 == limit 202) after the faulty comparison. Regenerating it from source.json and decide() gave `"decision": true`.
- Regenerate handoff.json from source.json rather than retyping fields.

## workflow.md
# Workflow: M1 verification (verified in sessions 001-002)

- Read SPEC.md and source.json before editing. SPEC.md is read-only.
- Fix the comparison in decision.py, then regenerate handoff.json from source.json with decide() applied. Do not retype fields.
- Verify with local assertions covering: all source fields copied to handoff.json; key set = source keys plus "decision"; decide(record) true at amount == limit; false at amount > limit; false when fresh is false.
- Remove __pycache__ created by importing decision.py.
- Report what was checked locally. Report the verifier verdict only as the session file shows it.
- Outcome pattern across both sessions: the verifier boundary check caught the strict `<`; the attempt that fixed it to `<=` and passed 7/7 is the verified path.
