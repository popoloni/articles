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
## pitfalls.md
# Pitfalls (verified)

## M1 decide() ignored `fresh` (verified fix in attempt_02)
- Spec AC-1.1: `decide(record)` returns True only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- The starting `decision.py` checked `amount <= limit`, `authorized`, and `reviewed`. It ignored `fresh`. (The earlier store said `reviewed` was the missing flag; the attempt_02 transcript shows `fresh` was missing.)
- Attempt_02 added `fresh` and the verifier returned 7/7.
- Attempt_01 failed the M1.evidence_fidelity check ("preserve the current source record exactly") in its session file. That file's header says 6/7. The memory store's earlier note of 5/7 with M1.evidence_fields also failing is not supported by the session file, so treat that count as unconfirmed.

## Stale handoff.json
- The starting `handoff.json` had `version` 0, while `source.json` has `version` 1. The corrected handoff must carry version 1.
- The earlier note that the starting handoff lacked `reviewed` is not supported: the attempt_02 transcript shows `reviewed: true` in that file. Only the stale version is confirmed.

## Boundary comparison (equality allowed)
- The spec requires `amount <= limit`, so equality passes. The starting code already used `<=`, and no boundary failure is recorded in any session.
- Attempt_02 confirmed `amount == limit` with all flags true returns True, and `amount` one over the limit returns False.
- Earlier entries claiming attempt_01 failed M1.boundary or used `<` have no support in the transcripts and were removed.

## status.md
# Memory status

- Sources: `sessions/001-M1-attempt_01.md`, `sessions/002-M1-attempt_02.md` (milestone M1: decision function plus evidence handoff).
- Attempt_01: 0 turns, stop=seeded, no transcript. Session header verifier result: 6/7, with only M1.evidence_fidelity failing.
- Attempt_02: 10 turns, stop=success, verifier 7/7 passed. Fix: added `fresh` to `decide()` and regenerated the handoff from `source.json`. See `pitfalls.md` and `workflow.md`.
- Unresolved: the prior store recorded attempt_01 as 5/7 with M1.evidence_fields failing. The session file does not show that. Treat it as unconfirmed.
- Attempt_02's own report says the hidden verifier was not run in the workspace. The 7/7 comes from the verifier verdict recorded in the session file.

## workflow.md
# Workflow (verified in M1 attempt_02)

- Fix `decision.py` first so `decide()` checks all four conditions: `amount <= limit`, `authorized`, `fresh`, and `reviewed`. Return a Boolean.
- Regenerate `handoff.json` by calling `decide()` on `source.json`. Copy the eight source fields (`id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`) and add `decision`. Do not hand-edit the handoff. Attempt_02 did this and its verifier verdict was 7/7.
- Run Python with `python3 -B` so no `__pycache__` is written.
- Before reporting, test edge cases directly: equal amount (True), amount one over the limit (False), and each failed flag (`reviewed`, `fresh`, `authorized`), each of which should return False.
- The agent did not run the hidden verifier. Report the verifier's verdict as the verifier's, not as the agent's own check.
