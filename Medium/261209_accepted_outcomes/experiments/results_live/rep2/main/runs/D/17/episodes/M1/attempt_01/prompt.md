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
# Milestone status: M1 (decision function + evidence handoff)

- AC-1.1: `decide(record)` in `decision.py` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality with the limit is allowed. The spec is `SPEC.md` in the workspace (seen in attempt_02).
- Handoff: `handoff.json` must copy every source field exactly, plus `decision`. Verifier checks: M1.evidence_fields and M1.evidence_fidelity.
- Status: PASSING per verifier in attempt_02 (10 turns, stop=success, verifier 7/7). Source: sessions/002-M1-attempt_02.md.
- attempt_01: 0 turns, stop=seeded, no work done. Verifier 6/7; the only FAIL was M1.evidence_fidelity ("preserve the current source record exactly").
- Corrected: the earlier "verifier 5/7, FAIL M1.evidence_fields" entry is not in the session file and was removed.
- Evidence is from one passing session only. Re-run the verifier if the code changes.

## pitfalls.md
# Pitfalls (verified)

## Decision function (verified in attempt_02, verifier 7/7)
- At the start of attempt_02, `decide()` used `amount <= limit`, `authorized`, and `reviewed`, but omitted `fresh`. The fix was adding `fresh` to the same `and` expression.
- Corrected: the earlier note said `reviewed` was missing. The session transcript shows `reviewed` present and `fresh` missing.
- Keep the `<=` comparison. The sessions give no evidence that the limit comparison is the bug.

## Handoff (verified by verifier verdicts)
- At the start of attempt_02, `handoff.json` was stale: `version` 2 while `source.json` had `version` 3. Its other fields were present.
- Corrected: the earlier note said `fresh` was missing from the handoff. The transcript shows it present.
- Do not hand-edit handoff values. Regenerate from `source.json` so every field matches the source exactly.

## Warnings
- A seeded 0-turn run is not a pass (attempt_01, verifier 6/7, FAIL M1.evidence_fidelity).
- The executor's own checks are not the pass signal. attempt_02 did not run the verifier itself; its pass came from the verifier verdict.

## workflow.md
# Workflow (verified in attempt_02, verifier 7/7)

1. Read `SPEC.md`, `source.json`, `decision.py`, and `handoff.json` in the workspace before editing.
2. In `decision.py`, make `decide()` return `bool(record['amount'] <= record['limit'] and record['authorized'] and record['fresh'] and record['reviewed'])`. Keep all four checks in one expression.
3. Regenerate `handoff.json` from `source.json`: load the source, copy every field, set `out['decision'] = decide(src)`, and write with `indent=2` plus a trailing newline. Do not hand-edit it. Run with `python3 -B` (no `__pycache__`) and `sys.path.insert(0, '.')` for the import.
4. Spot-check: amount == limit with all flags true returns True; amount == limit + 1 returns False; any single flag set to False returns False.
5. Pass signal: the verifier verdict, not the executor's own checks. Re-run the verifier if the code changes.
