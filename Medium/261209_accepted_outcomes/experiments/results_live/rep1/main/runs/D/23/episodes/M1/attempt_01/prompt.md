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
## handoff.md
# handoff.json (M1)

## Rule
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`. Omitting a source field (`reviewed` in attempt_01) failed the verifier.
- Set `decision = decide(source)`. Write indent=2 JSON with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a change keeps the old decision.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).

## Verified example
- sessions/002: R22 (amount 473, limit 474, all flags true, version 4, source_ref EVID-22-v4). Handoff has `decision: true`. Verifier: 7/7 passed.
- Correction: the earlier R21 example is not supported by the transcripts and was replaced.

## pitfalls.md
# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are ALL true.
- Equality is allowed (inclusive boundary). Recommendation only, no release side effect.
- Verified defect (sessions/002, starting state): the `fresh` gate was missing, so a stale record could return true. Fix: `and record['fresh']`. Verifier 7/7 after the fix.
- Correction: an earlier entry said `reviewed` was the missing gate. The sessions/002 transcript shows `reviewed` already present; `fresh` was the one missing.

## Handoff evidence failures (sessions/001, attempt_01)
- Verifier FAIL M1.evidence_fidelity: handoff was stale or missing evidence. Copy the current source record exactly.
- Session log also records FAIL M1.evidence_fields (`reviewed` missing). Unresolved: the session file header says 6/7 with only evidence_fidelity failing, while the session log says 5/7 with both failing. Check the verifier output before relying on either.

## Stale handoff (sessions/002)
- Starting handoff.json said `version: 3` while source.json said `4`. Regenerate it; do not patch it by hand.

## Boundary check cases (run after any change to decide())
- amount == limit (440 vs 440, all flags true) -> true
- amount > limit (441 vs 440, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false

## Unverified
- Earlier claims of a 6/7 boundary failure in attempt_01 and a `<` to `<=` fix are not supported by the session files and were dropped.

## session_log.md
# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, 0 s, stop=seeded, cost $0.000. No transcript.
- Verifier: conflicting counts. Session file: 6/7 with FAIL M1.evidence_fidelity. Session log: 5/7 with FAIL M1.evidence_fields and FAIL M1.evidence_fidelity.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: session file says 10 turns, 14 s, $0.004. Session log says 13 turns, 22 s, $0.006. Unresolved.
- Fixed the missing `fresh` gate in decide(); regenerated handoff.json by script from source.json (it had been stale at version 3); ran boundary checks.
- Verifier: 7/7 passed. This is the verified state of M1.

## Cross-session pattern
- Both attempts' verifier failures came from the same two places: decide() gates and handoff drift from source.json. Check both every time.

## Dropped from the store
- Unsupported claims removed: an 11-turn / $0.004 figure, a 6/7 boundary failure in attempt_01, a `<` to `<=` fix, an R18/R20 handoff example, and an R21 example.

## workflow.md
# Workflow (M1)

- Read the spec and source.json first, then the current decision.py and handoff.json.
- Confirm decide() matches AC-1.1: `amount <= limit` and gates on authorized, fresh, AND reviewed.
- Regenerate handoff.json by script from source.json, not by hand. Run scripts with `python3 -B` so no `__pycache__` is written (as in sessions/002).
- Verify with a one-off check of the boundary and failure cases, then the handoff key/value comparison.
- Self-checks are not the verifier's verdict. Report the verifier result as the outcome, and say when it is not yet known. (sessions/002's final message said the verifier had not run, while its header records 7/7 passed.)
