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
# Milestones (checked against session files)

## M1: release-decision recommendation (from specification)

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000. No agent work; the result reflects the seeded state. Verifier verdict: 6/7 passed. Only FAIL: `M1.evidence_fidelity` (stale or missing evidence; preserve the current source record exactly). The session file records no other FAIL.
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, 16 s, stop=success, cost $0.004. Verifier verdict: 7/7 passed.
  - Changed `decision.py` so `decide()` requires `fresh` as well as `authorized` and `reviewed`.
  - Regenerated `handoff.json` from `source.json` (it was at version 2 against the source's 3).
  - Source record in attempt 02: id R16, amount 371, limit 372, version 3, source_ref EVID-16-v3, decision true.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded values, do not use: source record R15 (355/355, EVID-15-v3) and R14 (336/338, EVID-14-v3); attempt 02 timings "10 turns, 15 s", "10 turns, 13 s" and "11 turns, 14 s"; attempt 01 "5/7" and "6/7 with FAIL M1.boundary" (neither is in the session file).

## pitfalls.md
# Pitfalls (corrections backed by session evidence)

## `decide(record)` must require authorized, fresh and reviewed (spec AC-1.1)

- Verified defect (attempt 02 transcript): the pre-fix `decide` omitted `fresh`. Attempt 02 fixed it, and the verifier then reported 7/7.
- Correct rule: return true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true.
- Boundary checks run in attempt 02: amount equal to limit gives true; amount one over limit gives false; `fresh`, `reviewed` or `authorized` set false each gives false.
- Not supported by the session files: the earlier claim that a `reviewed` omission caused the attempt 01 failures. The attempt 01 session has no transcript, so its cause is unknown.

## Handoff must match the source record exactly; regenerate it

- Attempt 01's verifier failed `M1.evidence_fidelity`: the evidence was stale or missing. Attempt 02 passed that check after regenerating `handoff.json` from `source.json`.
- The pre-fix handoff in attempt 02 had `version` 2 against the source's 3. Its other fields already matched the source.
- The agent's own summary said the handoff was missing a field. The transcript does not show that, so trust the file contents, not the summary.
- Do not hand-edit. Regenerate from the source, add `decision` from `decide()`, and check that all nine fields match.
- Do not carry over example records (R12, R14, R15) from notes. The source record is whatever `source.json` contains.

## workflow.md
# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent correctly said acceptance was pending; the verifier then reported 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its 6/7 verdict reflects the seed, not agent work.
- Pattern across both sessions: the only failing checks were evidence checks (`M1.evidence_fidelity`), and the fix was to regenerate outputs from the source file, not hand-edit them.
- Derive outputs from source files by regenerating them rather than editing them by hand. Attempt 02 did this for `handoff.json`, using `python3 -B` so no `__pycache__` is written.
- Before finishing, check each acceptance criterion at its boundary values: amount equal to limit, one over limit, and each of authorized, fresh, reviewed set false.
- Check every field the spec requires in each output, including `reviewed` in the handoff.
- Do not modify `SPEC.md` or `source.json`. Only the output files (`decision.py`, `handoff.json`) are in scope.
