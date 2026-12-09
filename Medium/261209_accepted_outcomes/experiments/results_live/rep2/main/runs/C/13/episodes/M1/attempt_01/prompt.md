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
# Codebase: M1 release-decision

- `decision.py` exposes `decide(record)`. Per AC-1.1 (quoted in the attempt_02 transcript from SPEC.md), it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Verified correction (attempt_02, verifier 4/4 passed): the original comparison was `amount < limit`. It was changed to `amount <= limit`. The other three checks were left unchanged.
- `handoff.json` holds the source fields from `source.json` plus a `decision` field, regenerated through `decide()`.
- Worked example from the attempt_02 transcript: record R12 (amount 304, limit 304, authorized/fresh/reviewed true, version 2, source_ref EVID-12-v2). Its `decision` was `false` before the fix and is `true` after it.
- `source.json` and `SPEC.md` are inputs and are not to be modified.

## open_questions.md
# Open questions

- **Conflicting attempt_01 verdict:** Its session file records 3/4 (FAIL M1.boundary). The prior store recorded 4/4 passed. The file has 0 turns, stop=seeded, and no transcript. Unresolved.
- **R08 carried-forward claim:** The prior store said R08 (amount 234, limit 236) has `decision` true. No session covers R08, so this is unverified and not kept as a lesson.
- **AC-1.3 (release decision is a recommendation only):** Unverified; the spec excerpt was truncated.
- **Verifier `__pycache__/` behavior:** Unknown. Only the agent's own `python3 -B` run was seen, and it left no cache.
- **Dropped unverified notes:** the chained-Bash approval note and the helper-file note are not confirmed by any session, so they are not kept as lessons.
- **Coverage:** Two sessions. Only attempt_02 has a transcript, so cross-session patterns are not yet established.

## pitfalls.md
# Pitfalls

- Boundary off-by-one (M1.boundary): using `<` between `amount` and `limit` rejects the equal case. AC-1.1 requires equality to pass. Attempt_02 fixed this with `<=`, and the verifier passed 4/4.
- Attempt_01 verdict conflict is unresolved. Its session file records 3/4 with FAIL on M1.boundary, while the prior store recorded 4/4 passed. That file has 0 turns and no transcript, so neither verdict can be relied on. See open_questions.md.

## workflow.md
# Workflow (M1 sessions)

- Pattern from attempt_02 (verifier 4/4 passed; transcript confirms the steps):
  1. Read SPEC.md, source.json, decision.py, and handoff.json.
  2. Make the minimal edit to the failing comparison (`<` to `<=`).
  3. Regenerate handoff.json from source.json through `decide()`, using `python3 -B` so no `__pycache__` is written.
  4. Spot-check the boundary and the failing flags: equal amounts pass, amount above limit fails, unauthorized fails.
- Treat the verifier's verdict as the pass criterion. Your own spot checks are supporting evidence only.
