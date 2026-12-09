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
# Milestone status: M1 (release-decision recommendation)

- Verified state: M1 passed 7/7 in the verifier verdict recorded for attempt_02 (session transcript 002-M1-attempt_02.md, header).
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed; all four conditions are required.
- Attempt_01 (sessions/001-M1-attempt_01.md): executor 0 turns, stop=seeded, no work done. Verifier verdict 6/7, failing M1.boundary (amount == limit must be allowed). This is a failure record, not evidence of a pass.
- Attempt_02 (sessions/002-M1-attempt_02.md): 10 turns, stop=success, verifier 7/7. Starting code had `amount < limit` (the boundary bug); `authorized`, `fresh`, `reviewed` were already checked. `handoff.json` had `decision: false` against `source.json` values that yield true.
- Superseded: earlier store notes claiming `fresh` was missing from `decide()`, `handoff.json` version was 1, and attempt_01 scored 6/7 with M1.evidence_fidelity or 5/7 with evidence_fields are not supported by the transcripts and have been removed.

## pitfalls.md
# Pitfalls

## Verified correction (attempt_02, verifier 7/7)
- `decide()` used `amount < limit`, rejecting amount == limit. Fix: `amount <= limit`. Keep all four conditions (`authorized`, `fresh`, `reviewed`, and the amount check).
- `handoff.json` was stale: `decision` was false although the record satisfies AC-1.1. Fix: regenerate it from `source.json` (see workflow.md); its evidence fields (`version`, `source_ref`) already matched the source.

## Pattern across sessions
- Boundary handling is the recurring defect: attempt_01 failed M1.boundary, and attempt_02 fixed the same `<` vs `<=` bug.
- Derived artifacts can drift from their source: `handoff.json` disagreed with `source.json` and the decision logic. Check both the code and the handoff.

## Warnings
- A seeded 0-turn run (attempt_01) is not a pass. Verify the code and the verifier verdict rather than trusting the seeded state.
- An executor's own checks are not the pass signal; attempt_02's final message stated the verdict was still pending.

## workflow.md
# Workflow

## Verified (attempt_02, verifier 7/7)
- Read SPEC.md, source.json, decision.py, and handoff.json before editing.
- Check `decide()` against all four AC-1.1 conditions: `amount <= limit`, `authorized`, `fresh`, `reviewed`.
- Fix `decision.py` first. Then regenerate `handoff.json` by calling `decide()` on `source.json` and writing the full source record plus `"decision"`. Do not hand-edit it.
- Test after the fix: amount == limit with all flags true (expect true); amount = limit + 1 (expect false); each of `authorized`, `fresh`, `reviewed` set to False (expect false).
- When importing workspace modules, use `sys.path.insert(0, '.')` and remove `__pycache__` afterwards.
- The verifier's verdict is the pass signal, not the executor's own checks.
