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
## pitfalls.md
# Pitfalls (verified)

## Missing `reviewed` in decide() and handoff (M1.evidence_fields, M1.evidence_fidelity)
- Spec AC-1.1: `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- The starting `decision.py` checked only `amount <= limit`, `authorized`, and `fresh`. It ignored `reviewed`.
- The starting `handoff.json` lacked the `reviewed` field.
- Attempt_01's verifier failed M1.evidence_fields ("copy all obligations including reviewed") and M1.evidence_fidelity ("preserve the current source record exactly").
- Attempt_02 fixed both: it added `reviewed` to `decide()` and regenerated the handoff from the source record. Verifier result: 7/7.

## Boundary comparison (equality allowed)
- The spec requires `amount <= limit`, so equality passes. The attempt_02 starting code already used `<=`.
- Attempt_02 confirmed `amount == limit` with all flags true returns True, and `amount` one over the limit returns False.
- Note: an earlier entry claimed attempt_01 used `<` and failed M1.boundary. No session transcript supports this, so it was removed.

## status.md
# Memory status

- Sources: `sessions/001-M1-attempt_01.md`, `sessions/002-M1-attempt_02.md` (milestone M1: decision function plus evidence handoff).
- Attempt_01: verifier 5/7. Failed M1.evidence_fields and M1.evidence_fidelity. The session file records no boundary failure (see the correction in `pitfalls.md`). The attempt ran 0 turns, so its transcript is empty.
- Attempt_02: verifier 7/7 passed (stop=success, 11 turns). Its fix is the verified correction; see `pitfalls.md`.
- Corrected from the prior store: attempt_01's score was recorded as 6/7 and its failure as M1.boundary. The session header says 5/7, with M1.evidence_fields and M1.evidence_fidelity failing.
- Attempt_02 did not run the hidden verifier itself. The 7/7 result comes from the verifier verdict in the session header.

## workflow.md
# Workflow (verified in M1 attempt_02)

- Fix `decision.py` first so `decide()` checks all four conditions (`amount <= limit`, `authorized`, `fresh`, `reviewed`).
- Regenerate `handoff.json` by calling `decide()` on `source.json`, then write the source fields plus `decision`. Do not hand-edit the handoff. Attempt_02 did this and passed 7/7.
- Handoff fields: `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`, `decision`.
- Run Python with `python3 -B` so no `__pycache__` is written. Attempt_02 did this. (The earlier note about deleting `__pycache__` afterward is not in any transcript.)
- Test edge cases directly before reporting: equal amount, amount over limit, and each failed flag (`reviewed`, `fresh`).
- The hidden verifier was not run by the agent. Report the verifier result as the verifier's verdict, not as the agent's own check.
