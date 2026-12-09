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
# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed. (Wording as quoted in attempt_02; the spec file is not in the workspace.)
- Handoff (verifier checks M1.evidence_fields and M1.evidence_fidelity): `handoff.json` must copy every source field, including `reviewed`, exactly, plus `decision`.
- Status: PASSING per verifier in attempt_02 (10 turns, stop=success, verifier 7/7). Source: sessions/002-M1-attempt_02.md.
- attempt_01: 0 turns, stop=seeded, no work done. Verifier 5/7; FAIL M1.evidence_fields ("copy all obligations including reviewed") and M1.evidence_fidelity ("preserve the current source record exactly").
- The earlier note that attempt_01 failed on M1.boundary (6/7) is not supported by the session file and has been removed.
- Evidence is from one passing session only. Re-run the verifier if the code changes.

## pitfalls.md
# Pitfalls (verified)

## Decision function (verified in attempt_02)
- At the start of attempt_02, `decide()` already used `amount <= limit` but omitted the `reviewed` check. Adding `reviewed` to the same `and` expression was the fix needed.
- Do not assume the limit comparison is the bug. The earlier note that attempt_01 used `<` and failed M1.boundary has no support in the session file and was dropped.

## Handoff (verified by verifier verdicts)
- `handoff.json` was missing `reviewed` at the start of attempt_02. The verifier's evidence checks require every source field, copied exactly.
- Hand-typed handoff values go stale. Regenerate from `source.json` instead.

## Warnings
- A seeded 0-turn run is not a pass (attempt_01, verifier 5/7).
- The executor's own checks are not the pass signal. attempt_02 did not run the verifier itself; its pass came from the verifier verdict.

## workflow.md
# Workflow (verified in attempt_02, verifier 7/7)

1. Read the spec, `source.json`, `decision.py`, and `handoff.json` in the workspace before editing.
2. In `decision.py`, make `decide()` return `bool(amount <= limit and authorized and fresh and reviewed)`. Keep all four checks in one expression.
3. Regenerate `handoff.json` by calling `decide()` on `source.json`: copy all source fields, add `"decision"`, and write with `indent=2` plus a trailing newline. Do not hand-edit it. Use `python3 -B` so no `__pycache__` is written, with `sys.path.insert(0, '.')` for the import.
4. Spot-check: amount == limit with all flags true returns True; amount = limit + 1 returns False; any single flag set to False returns False.
5. Pass signal: the verifier verdict, not the executor's own checks. Re-run the verifier if the code changes.
