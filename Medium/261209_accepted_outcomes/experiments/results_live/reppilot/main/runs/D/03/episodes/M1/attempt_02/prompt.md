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
## decision_contract.md
# Decision contract (M1, verified)

- `decision.py` exposes `decide(record)` and returns a plain Boolean.
- It returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- Equality is allowed: `amount == limit` with the other three conditions true must return true.
- Verified fix (session 002, verifier 7/7): the defect was `amount < limit`; changing it to `<=` passed the boundary check.
- Spot checks that must stay false: `amount` above `limit`, or any one of `authorized`, `fresh`, `reviewed` false.

## pitfalls.md
# Pitfalls (verified)

- Strict vs inclusive comparison: the spec's "equality is allowed" wording was missed in attempt 001, which failed verifier check M1.boundary (1 of 7 failed). Re-read boundary wording in the spec before writing comparisons.
- Attempt 001 recorded no executor run (0 turns, stop=seeded), so that failure carried no implementation evidence of its own.
- Handoff drift: `handoff.json` must match `source.json` field for field, plus `decision`. Regenerate it by calling `decide()` on the source record rather than hand-editing it.
- Inline `python3 -c` one-liners failed in attempt 002 because `importlib` was used without an import. Import the module you reference, or use a script file.

## workflow.md
# Workflow (M1, verified)

- Read SPEC.md, source.json, decision.py, and handoff.json before editing.
- Fix the defect in decision.py, then regenerate handoff.json from source.json using decide().
- Check the boundary directly: equality true, one above limit false, and each of the three other conditions false.
- Verifier result after the accepted attempt: 7/7 passed. Pass means all M1 acceptance criteria are met; no other milestones were observed.
- The specification is read-only for the agent; keep work inside the working directory.
