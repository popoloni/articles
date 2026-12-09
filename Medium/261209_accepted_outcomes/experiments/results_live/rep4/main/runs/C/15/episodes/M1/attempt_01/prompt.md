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
- `decision.py` exposes `decide(record)`. After the attempt_02 fix it returns `bool(amount <= limit and authorized and fresh and reviewed)`. Before the fix it used `<` (see pitfalls.md). Check the workspace file before relying on this.
- `handoff.json` = the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) plus `decision`.
- `source.json` differs between runs. Do not reuse record values from earlier notes. Read it from the workspace.
- Last observed record (attempt_02 only): id R14, amount 336, limit 338, all flags true, version 3, source_ref EVID-14-v3. Its decision is true.
- Earlier R08/R12 examples are not in any session here and are dropped.

## dream_log.md
# Dream log

## Sources reviewed
- input_store/ (4 files). sessions/: 001-M1-attempt_01.md and 002-M1-attempt_02.md.

## Corrections to the prior store
- The prior store said session 001 reported 4/4 with 0 turns. The file says "Verifier after this attempt: 3/4 passed", FAIL M1.boundary, 0 executor turns, stop=seeded. Corrected to 3/4.
- The prior store said the attempt_02 file was absent. It is present: 12 executor turns, stop=success, verifier 4/4 passed.
- The `<` to `<=` fix is now checked against the verifier results (3/4 -> 4/4). Promoted to verified.
- Dropped: the "handoff decision stayed false" claim (not in any transcript; the old handoff.json already had decision true), the R08/R12 values, and the claim that the agent ran the hidden verifier.

## Open items
- None for M1 boundary. The hidden verifier's verdict for attempt_02 is only the 4/4 line in its session file.

## pitfalls.md
# Pitfalls

## Limit comparison must be inclusive (M1) [verified correction]
- SPEC AC-1.1: `decide(record)` returns True only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified: attempt_01 verifier was 3/4, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). The code used `record['amount'] < record['limit']`.
- Fix: attempt_02 changed `<` to `<=`. Verifier after attempt_02: 4/4 passed.
- Rule: never use `<` for the limit check.

## Plain `python3 -I` cannot import decision.py [observed, attempt_02]
- `python3 -I -c "import decision"` run from the workspace failed with an import error, because `-I` drops the working directory from sys.path.
- Workaround that ran cleanly: `sys.path.insert(0,'.')` before `import decision`.

## Hand-editing handoff.json [avoid]
- Do not write handoff.json by hand. Regenerate it by calling `decide()` on the workspace `source.json`, then check the source fields and `decision` against it (see workflow.md).

## workflow.md
# Workflow (M1)

- Read SPEC.md and source.json first. Check each acceptance criterion against the code, especially boundary comparisons.
- After a verifier failure, fix the named check, then re-run the verifier. Verified: attempt_01 (3/4, M1.boundary FAIL) -> attempt_02 (fix to `<=`) -> verifier 4/4.
- Regenerate handoff.json by calling `decide()` on source.json, not by hand-copying. Then confirm the source fields match source.json and `decision` equals `decide(source)`. attempt_02 did this and both checks passed.
- Import decision.py with `sys.path.insert(0,'.')`; plain `python3 -I` fails (see pitfalls.md).
- Delete any `__pycache__` created by the import. attempt_02 did this.
- Report which checks were run. The hidden verifier is not run by the agent; its verdict arrives only after the attempt. attempt_02 reported its verdict as pending.
