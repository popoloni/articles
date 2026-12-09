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

- Attempt 01 (`001-M1-attempt_01`): executor 0 turns, 0 s, stop=seeded, cost $0.000. No agent work; the state was seeded. Verifier after this attempt: 6/7 passed, with one FAIL: `M1.boundary` (amount == limit must be allowed when all other conditions hold). Corrected: the earlier note of 7/7 for this attempt contradicts the session header and is withdrawn.
- Attempt 02 (`002-M1-attempt_02`): executor 10 turns, 13 s, stop=success, cost $0.004. Verifier after this attempt: 7/7 passed.
  - Fix: `decide()` changed from `amount < limit` to `amount <= limit`. The `authorized`, `fresh` and `reviewed` checks were already present.
  - Source record used: id R18, amount 406, limit 406, authorized/fresh/reviewed true, version 3, source_ref EVID-18-v3.
  - Pre-fix handoff had `decision: false`; after regeneration it is `true`.
- Only the independent verifier verdict counts as a pass. An agent's self-check is not confirmed until the verifier reports.
- Superseded, do not use: source records R14, R15, R16 from earlier notes; attempt 02 timings 15 s, 16 s and 14 s (the session header says 13 s).

## Current M1 state

- The verified boundary fix (`<=`) is the only change recorded as verified.
</content>

## pitfalls.md
# Pitfalls (corrections backed by session evidence)

## `decide(record)`: amount equality must pass (spec AC-1.1)

- Defect seen in attempt 01: the verifier failed `M1.boundary` (6/7). The cause was the strict comparison `amount < limit`, which rejected amount == limit.
- Fixed in attempt 02 with `amount <= limit`; the verifier then reported 7/7.
- Correct rule: return true only if `amount <= limit` and `authorized`, `fresh` and `reviewed` are all true.
- Boundary checks run in attempt 02: equal amount with all flags true gives true; amount one over limit gives false; `authorized`, `fresh` or `reviewed` set false each gives false.
- Withdrawn: earlier claims that a missing `fresh` check or a `reviewed` omission caused failures. Neither appears in the session files.

## Handoff must match the source record exactly; regenerate it

- Attempt 02 regenerated `handoff.json` from `source.json` and set `decision` from `decide()`. The pre-fix handoff carried `decision: false` because of the boundary bug.
- Do not hand-edit. Regenerate from the source, add `decision`, and check every field the spec requires.
- Do not reuse example records from notes (R14, R15, R16). Use whatever `source.json` contains.
- Withdrawn: earlier claims of a `version` mismatch (2 vs 3) and a failed `M1.evidence_fidelity`. The session files do not support them.

## workflow.md
# Workflow (verified practice only)

- Pass/fail is decided by the independent verifier. An agent's self-check is not confirmed until the verifier reports. In attempt 02 the agent correctly said acceptance was pending; the verifier then reported 7/7.
- Confirm the executor actually ran. Attempt 01 had 0 executor turns (seeded state), so its verdict reflects the seeded state, not agent work.
- Derive outputs by regenerating them from source files, not by hand-editing. Attempt 02 used `python3 -B` so no `__pycache__` is written.
- Before finishing, check each acceptance criterion at its boundary values: amount equal to limit, one over limit, and each of `authorized`, `fresh`, `reviewed` set false.
- Check every field the spec requires in each output, including `reviewed` in the handoff.
- Do not modify the specification or `source.json`. Only the output files are in scope.
