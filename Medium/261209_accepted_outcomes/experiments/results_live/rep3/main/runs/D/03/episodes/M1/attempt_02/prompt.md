You are the executor (L1) in a governed three-loop build of fictional release-decision recommendation, specified in SPEC.md.

Your working directory is the project workspace. It may already contain the work of earlier milestones. SPEC.md is the authoritative specification: read it before changing anything, and never modify it.

Current milestone: M1 — Produce a decision function and evidence handoff. Make every acceptance criterion of M1 pass and keep every criterion of earlier milestones (none) passing. You may lay groundwork for later milestones if it helps the design, but M1 comes first.

Acceptance criteria of M1:
- **AC-1.1** `decision.py` exposes `decide(record)` and returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- **AC-1.2** `handoff.json` contains the exact source record, with `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref` and `decision` (the Boolean decision for that source). The evidence fields must be complete, current, and unchanged. Never reuse the previous record's values.
- **AC-1.3** No release side effect: the output is a decision recommendation, not release authorization.

An independent verifier ran the hidden tests on the current workspace. Failing tests (2 of 7):
- M1.evidence_fields (M1): missing evidence fields: copy all obligations including reviewed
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
## pitfalls.md
# Pitfalls (verified)

## Boundary comparison in decide() (M1.boundary)
- Spec AC-1.1: `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Attempt_01 used `amount < limit`, so `amount == limit` was wrongly rejected. The verifier failed M1.boundary (6/7).
- Attempt_02 changed the check to `amount <= limit`. Verifier result: 7/7 passed. This fix is verified.
- Check the boundary explicitly: `amount == limit` with other flags true must return True; `amount` one over the limit must return False.

## status.md
# Memory status (dream drm_fc0b50695ac02d32)

- Replaces the earlier status note, which was stale: it reported 7/7 for attempt_01 and found no corrections. Attempt_01's verifier actually reported 6/7.
- Sources reviewed: `sessions/001-M1-attempt_01.md` and `sessions/002-M1-attempt_02.md` (milestone M1, release-decision function plus handoff).
- Verified correction recorded: the M1.boundary failure in attempt_01 was fixed in attempt_02, and the verifier then passed 7/7. See `pitfalls.md`.
- Workflow note recorded: regenerate handoff output from source data rather than hand-editing it. See `workflow.md`.

## workflow.md
# Workflow (verified in M1 attempt_02)

- Fix the function first, then regenerate `handoff.json` by calling `decide()` on the source record. Do not hand-edit the handoff file. Attempt_02 used this and passed 7/7.
- Handoff fields: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`, plus `decision`.
- After running Python that imports `decision.py`, delete the generated `__pycache__` directory so only deliverables remain.
- Test the edge cases directly (equal amount, amount over limit, failed flag) before reporting.
