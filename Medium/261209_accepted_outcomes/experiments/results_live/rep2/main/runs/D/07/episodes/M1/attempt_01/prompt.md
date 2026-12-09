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

- Attempt_01 (session 001): executor ran 0 turns and changed nothing (stop=seeded, cost $0). Verifier verdict 6/7, failing M1.boundary ("amount == limit must be allowed when all other conditions hold"). Earlier notes claiming 7/7 for this attempt are contradicted by the session file.
- Attempt_02 (session 002): executor ran 9 turns (stop=success). Verifier verdict 7/7 passed. This is the verified passing state for M1.
- Spec AC-1.1 (as quoted in session 002): `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Correction that achieved 7/7: `decision.py` used strict `<`; changed to `<=`. Handoff `decision` was false as a consequence and became true after regeneration.
- See pitfalls.md and workflow.md.

## pitfalls.md
# Pitfalls

## Verified
- Boundary bug: `decide()` used strict `amount < limit`, but AC-1.1 allows equality. The verifier failed M1.boundary on attempt_01 for this reason. Fix: use `amount <= limit`. Verified by attempt_02 (7/7).
- A stale derived output can follow from the same bug: `handoff.json` carried `"decision": false` while source values were valid. Regenerating it from source.json with the fixed `decide()` gave `decision: true`.
- Do not treat a seeded 0-turn run as a pass. Attempt_01 did no work and failed the verifier; check the code yourself.

## workflow.md
# Workflow

## Verified (attempt_02 transcript, verifier 7/7)
- Read the spec, source.json, and existing workspace files (SPEC.md, source.json, decision.py, handoff.json) before editing.
- Fix the code first, then regenerate derived outputs (handoff.json) from source.json by calling `decide()`, rather than hand-editing them.
- Import workspace modules with `sys.path.insert(0, '.')`, and remove `__pycache__` afterwards.
- The verifier's verdict, not the executor's self-checks, is the pass signal. After fixing, test the boundary (amount == limit with all flags true), one step above it, and each flag set to False.
