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
# Milestone M1 (release-decision recommendation)

## Status by session
- Session 001, attempt_01: executor ran 0 turns (stop=seeded, cost $0.000). Verifier verdict: 3/4 passed. FAILED M1.boundary: amount == limit must be allowed when all other conditions hold. (Supersedes the earlier "4/4 pass" entry, which the session record contradicts.)
- Session 002, attempt_02: executor ran 9 turns (stop=success, cost $0.003). Verifier verdict: 4/4 passed.

## Verified correction (from the failing-then-passing pair)
- The M1.boundary failure in attempt_01 was caused by a strict `<` comparison in `decision.py`, where SPEC AC-1.1 requires `<=` (equality allowed).
- attempt_02 changed the comparison to `record['amount'] <= record['limit']` and the verifier then passed 4/4. This is the verified fix.
- Lesson: for AC-1.1, the amount/limit check is inclusive. Do not use `<`.
- The other AC-1.1 conditions (`authorized`, `fresh`, `reviewed`) must all be true; the decision is a Boolean only.

## Checks that held in attempt_02 (not verifier-confirmed beyond the 4/4 total)
- `handoff.json` already matched the source record fields plus `decision`; the recomputed decision stayed true (AC-1.2).
- No release action is performed by `decision.py` or `handoff.json` (AC-1.3).
- Neither `SPEC.md` nor `source.json` was modified.

## Open questions
- Session 001 has no executor turns, so it gives no evidence about how M1 was built; the 3/4 result only describes the seeded state.
- Not verified and not curated: a Python check run with `python3 -I` failed to import the local module because `-I` removes the working directory from sys.path. The agent worked around it with an explicit sys.path insert. This was a self-correction, not a verifier correction, so it is left out of the lessons.
- Future sessions should be checked for verifier verdicts before adding further lessons.
