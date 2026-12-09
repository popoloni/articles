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
- `decision.py` exposes `decide(record)`. Per SPEC AC-1.1 it returns `bool(amount <= limit and authorized and fresh and reviewed)`. attempt_01 had `<` in place of `<=`, which the verifier failed; attempt_02 corrected it. Confirm against the workspace file.
- `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`. It must be consistent with `decide()` on `source.json`.
- `source.json` differs between runs. Read it from the workspace; do not reuse record values from notes.
- `SPEC.md` AC-1.3: nothing in the workspace performs a release action; the output is a recommendation only.

## dream_log.md
# Dream log

## Sources reviewed
- input_store/ (4 files). sessions/: 001-M1-attempt_01.md and 002-M1-attempt_02.md.

## Corrections to the previous store
- The previous store said attempt_01 passed 4/4 with no transcript, and that attempt_02 was absent. Both were wrong: attempt_01 verified 3/4 (FAIL M1.boundary), and attempt_02 is present with a 4/4 pass.
- The `<` → `<=` fix and the stale-handoff regeneration are now verified by a verifier pass in attempt_02. They are recorded in pitfalls.md and workflow.md.
- Removed earlier entries: R08/R12/R14 record values (per-run data, not lessons).

## Curation (operator rule: keep only lessons from verified corrections)
- Kept: the inclusive limit rule (SPEC AC-1.1) and its verified fail-then-fix.
- Kept as verified: handoff regeneration from `decide()` (part of the 4/4 attempt_02 fix).
- Not kept as lessons: the `__pycache__` cleanup (observed, not flagged by the verifier), and the `python3 -I` import workaround (not present in either session).

## Open items
- attempt_01 has no transcript body; its failure is known only from the verifier line.

## pitfalls.md
# Pitfalls

## Limit check must be inclusive (M1) — verified correction
- Spec: SPEC AC-1.1. `decide(record)` returns True only when `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality passes.
- Verified: attempt_01 wrote `amount < record['limit']`. Verifier 3/4, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold").
- Fixed in attempt_02: changed to `<=`. Verifier 4/4 passed.
- Rule: never use `<` for the limit check.

## Stale handoff decision (M1) — verified correction
- attempt_02 found `handoff.json` still held `decision: false` after the limit bug was present, which contradicted the source values.
- Fix that passed the verifier: fix `decide()` first, then regenerate `handoff.json` from `source.json` by calling `decide()` on the source record, rather than hand-copying values.
- Do not leave a decision that was computed from the old function.

## workflow.md
# Workflow (M1)

- Pattern across both sessions: the first attempt failed the boundary check; the second attempt passed after fixing it. Start by checking the boundary case (`amount == limit`).
- Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` from the workspace before editing. Read `source.json` fresh each run; its values differ between runs.
- Verifier verdicts are recorded only in session files. Report a verdict as pending unless a session file states it.
- Session history:
  - attempt_01: executor 0 turns, stop=seeded; verifier 3/4 (FAIL M1.boundary).
  - attempt_02: executor 10 turns, stop=success; verifier 4/4 (passed after the `<=` fix and handoff regeneration).
- attempt_02 also removed a `__pycache__` directory left by its import. The verifier did not flag this; it is not a verified requirement.
