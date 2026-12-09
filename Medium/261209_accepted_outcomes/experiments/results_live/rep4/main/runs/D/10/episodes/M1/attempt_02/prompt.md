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
## milestones.md
# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): seeded run, executor 0 turns, 0 s, stop=seeded, cost $0.000, no agent edits. Independent verifier: 5/7 passed. FAIL `M1.evidence_fields` (missing evidence fields: copy all obligations including reviewed). FAIL `M1.evidence_fidelity` (preserve the current source record exactly).
- Correction: the earlier store said attempt 01 was 6/7 with a FAIL on `M1.boundary`. The session file does not show that. Its verifier report is 5/7 with the two failures above.
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, 11 s, stop=success, cost $0.003. Verifier: 7/7 passed.
- Correction: the earlier store's 7 turns, 13 s, $0.004 figures are not in the session file. The session shows 10 turns, 11 s, $0.003.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.

## pitfalls.md
# Pitfalls (corrections backed by verifier results)

## `decide(record)` must check `reviewed` (spec AC-1.1)

- Verified: attempt 01's `decision.py` checked only `amount <= limit`, `authorized` and `fresh`. It ignored `reviewed`. The verifier reported FAIL `M1.evidence_fields` and FAIL `M1.evidence_fidelity`.
- Verified fix (attempt 02): `decide` returns true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true. The verifier then reported 7/7.
- Equality is allowed by the spec (`amount <= limit`). Attempt 02 checked this at the boundary: equal gave true, one over gave false, one under gave true.
- Before finishing, test: equal amount (true), one over limit (false), one under limit (true), and each of authorized, fresh and reviewed set to false (false).
- Note: the earlier store's claim that `<` caused an `M1.boundary` failure in attempt 01 is not supported by the session. Attempt 02's starting file already used `<=`.

## Handoff must be derived from the source record (M1)

- Verified: attempt 02 regenerated `handoff.json` by copying the fields of `source.json` (id, amount, limit, authorized, fresh, reviewed, version, source_ref) and adding `decision` from `decide()`. It did not hand-edit the file. The verifier reported 7/7.
- Attempt 01's handoff omitted `reviewed`, which is one cause of its evidence failures.
- Check that `decision` agrees with `decide()` on `source.json`, and that every source field, including `reviewed`, is present.

## workflow.md
# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent said acceptance was pending. The verifier later reported 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its verifier failures reflect the seed, not agent work.
- Derive outputs from source files by regenerating them rather than editing them by hand. Attempt 02 did this for `handoff.json` and it passed.
- Before finishing, check each acceptance criterion at its boundary values, including the equality case on limits.
- Check every field the spec requires in each output. Both attempt 01 failures were about missing evidence fields.
