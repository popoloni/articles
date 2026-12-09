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
# Codebase: M1 decision task

- Workspace files: `SPEC.md`, `source.json`, `decision.py`, `handoff.json`.
- `decision.py` exposes `decide(record)`. Required form (SPEC AC-1.1, confirmed by the attempt_02 transcript): `bool(amount <= limit and authorized and fresh and reviewed)`.
- `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`. It must match `decide()` run on `source.json`.
- `source.json` differs between runs. Read it from the workspace; do not reuse record values from notes.
- SPEC AC-1.3 (per earlier notes, not checked against SPEC.md): the workspace performs no release action; output is a recommendation only.

## dream_log.md
# Dream log

## Sources reviewed
- input_store/ (4 files). sessions/: 001-M1-attempt_01.md and 002-M1-attempt_02.md.

## Corrections to the previous store
- The previous dream_log said 002 was absent. It is present; attempt_02 is verified (verifier 4/4 passed).
- The previous store said attempt_01 passed 4/4. Session 001 states 3/4, FAIL M1.boundary. The 3/4 FAIL is the verified verdict.
- The previous "boundary fail-then-fix" lesson is now verified: 001 shows the failure, 002 shows the `<=` fix and the 4/4 pass.

## Curation (operator rule: keep only lessons from verified corrections)
- Kept: inclusive limit check (verified by 001 FAIL and 002 PASS).
- Kept with caveat: regenerate `handoff.json` via `decide()` (used in the passing attempt, not isolated by the verdict).
- Removed: per-run record values (R08/R12/R14/R20); `__pycache__` cleanup; `python3 -I` workaround (not in any session).

## Open items
- SPEC AC-1.3 and the rest of SPEC.md are not in the sessions; confirm them from the workspace SPEC.md before relying on them.

## pitfalls.md
# Pitfalls

## Limit check must be inclusive (M1) — verified correction
- Verified: attempt_01 verifier 3/4, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). The seeded `decision.py` used `amount < record['limit']`.
- Verified fix: attempt_02 changed the check to `amount <= limit`. Verifier 4/4 passed.
- Rule: `decide(record)` returns `bool(amount <= limit and authorized and fresh and reviewed)`. Test `amount == limit` with all other conditions true.

## Handoff regeneration — used in the passing attempt, not separately verified
- attempt_02 regenerated `handoff.json` by running `decide()` on `source.json` rather than editing the file by hand. The 4/4 verdict covers the whole attempt, so this step is not isolated as a verified correction.

## workflow.md
# Workflow (M1)

- Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` from the workspace before editing. Read `source.json` fresh each run; its values differ between runs.
- Verifier verdicts come from session files only. Report a verdict as pending unless a session file states it.
- Session history (sessions/ holds 2 sessions):
  - attempt_01: executor 0 turns, stop=seeded, cost $0.000. Verifier 3/4 passed; FAIL M1.boundary.
  - attempt_02: executor 10 turns, stop=success. Verifier 4/4 passed. Fixed `<` to `<=` in `decide()` and regenerated `handoff.json` through `decide()`.
- Pattern: the verifier checks the boundary case (`amount == limit`). Test it explicitly before reporting M1 complete.
