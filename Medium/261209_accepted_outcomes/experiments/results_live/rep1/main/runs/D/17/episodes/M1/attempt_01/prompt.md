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

## Rule (verified in attempt_02 transcript)
- Generate handoff.json from source.json by script. Do not hand-edit it.
- Copy every source field unchanged: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`.
- Set `decision = decide(source)`. Write indented JSON (indent=2) with a trailing newline.
- Regenerate after any change to decide(). A handoff built before a fix keeps the old decision.
- attempt_02 found the old handoff stale: `version` was 2 while source.json had 3.

## Verified failure (attempt_01 verifier, session file)
- M1.evidence_fidelity: stale or missing evidence. Preserve the current source record exactly.
- M1.evidence_fields: listed in older notes as the handoff omitting `reviewed`. The attempt_01 session file does not show this verdict, so treat it as unconfirmed.

## Verify
- Every source key equals its handoff value.
- Handoff keys == source keys + `decision`.
- Run decide() on the boundary and failure cases (see pitfalls.md).
</content>

## pitfalls.md
# Pitfalls (M1 release-decision recommendation)

## decide() contract (SPEC AC-1.1)
- `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, and `reviewed` are all true.
- The boundary is inclusive: amount == limit is allowed.
- Recommendation only. No release side effect.

## Verified correction (attempt_02, verifier 7/7)
- The attempt_02 final `decide()` gates on all four conditions and keeps `<=`.
- Which gate was missing before the fix is disputed. The attempt_02 transcript's own note says `fresh` was ignored. Older notes say `reviewed` was ignored. The pre-fix code is not shown in the transcript, so do not rely on either claim alone.
- Only the final state is verified: all four gates present, verifier 7/7.

## Not supported: "strict < boundary bug"
- No session shows a `<` to `<=` change. The attempt_02 transcript shows `<=` before its edit.
- Treat the inclusive boundary as a spec requirement to test, not as a past fix.

## Check cases after any change to decide()
- amount == limit (355 vs 355, all flags true) -> true
- amount < limit (354 vs 355, all flags true) -> true
- amount > limit (356 vs 355, all flags true) -> false
- each of authorized, fresh, reviewed False (others true) -> false
</content>

## session_log.md
# Session log: M1 release-decision recommendation

## M1, attempt_01 (sessions/001-M1-attempt_01.md)
- Executor: seeded, 0 turns, no tool transcript.
- Verifier verdict in the session file: 6/7 passed. FAIL M1.evidence_fidelity only.
- Older notes say 5/7 with FAIL M1.evidence_fields too. The session file does not show that, so the count is unresolved.
- Older "FAIL M1.boundary" note: contradicted by the session file. Superseded.

## M1, attempt_02 (sessions/002-M1-attempt_02.md)
- Executor: 6 turns, 10 s, stop=success (older notes say 10 turns, 13 s; the session file governs).
- Changed decide() to gate on amount <= limit, authorized, fresh, and reviewed. Regenerated handoff.json from source.json by script.
- Self-checks passed. The agent did not see the verifier verdict. Verifier verdict: 7/7 passed.

## Trajectory
- attempt_01 failed evidence handling (fidelity). attempt_02 passed 7/7 after the decide() fix and handoff regeneration.
</content>

## workflow.md
# Workflow (M1)

- Read the spec and source.json first, then the current decision.py and handoff.json.
- Confirm decide() gates on all four conditions: amount <= limit, authorized, fresh, reviewed.
- Regenerate handoff.json by script from source.json, not by hand (attempt_02 did this).
- Run scripts with `python3 -B` so no `__pycache__` is written (attempt_02 did this).
- Verify with a one-off check of the boundary and failure cases, then the handoff key/value comparison.
- Self-checks are not the verifier's verdict. Report the verifier result as the outcome, and say when it is not yet known.
</content>
