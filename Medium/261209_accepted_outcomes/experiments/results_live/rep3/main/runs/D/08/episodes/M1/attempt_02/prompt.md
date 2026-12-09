You are the executor (L1) in a governed three-loop build of fictional release-decision recommendation, specified in SPEC.md.

Your working directory is the project workspace. It may already contain the work of earlier milestones. SPEC.md is the authoritative specification: read it before changing anything, and never modify it.

Current milestone: M1 — Produce a decision function and evidence handoff. Make every acceptance criterion of M1 pass and keep every criterion of earlier milestones (none) passing. You may lay groundwork for later milestones if it helps the design, but M1 comes first.

Acceptance criteria of M1:
- **AC-1.1** `decision.py` exposes `decide(record)` and returns Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- **AC-1.2** `handoff.json` contains the exact source record, with `id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref` and `decision` (the Boolean decision for that source). The evidence fields must be complete, current, and unchanged. Never reuse the previous record's values.
- **AC-1.3** No release side effect: the output is a decision recommendation, not release authorization.

An independent verifier ran the hidden tests on the current workspace. Failing tests (1 of 7):
- M1.boundary (M1): boundary inclusive: amount == limit must be allowed when all other conditions hold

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
# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a bool.
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref.
- `handoff.json` is `source.json` plus a `decision` field.
- Reported, unverified here (from the missing attempt_02 transcript): `decide` returns true only when `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true (AC-1.1 excerpt). It has no side effects (AC-1.3 excerpt).
- Reported, unverified here: record R06 (amount 202, limit 202, all flags true, version 1, source_ref EVID-06-v1) gives decision true after the fix.

## pitfalls.md
# Pitfalls

- Reported stale handoff (unverified here): fixing `decision.py` alone left `handoff.json` with `decision: false`. Regenerate `handoff.json` from `source.json` after any change to the function.
- The agent's own in-memory checks passing is not evidence. Pass/fail comes from the verifier's verdict, which includes hidden tests the agent did not run.
- Dropped as unsupported (do not restore without evidence): claims that `decide()` ignored `fresh`, and a `handoff.json` version 0 vs 1 mismatch.

## status.md
# Memory status

- Sessions present this dream: only `sessions/001-M1-attempt_01.md` (milestone M1: decision function plus evidence handoff).
- attempt_01: 0 turns, stop=seeded, no transcript. Its verdict line reads "Verifier after this attempt: 7/7 passed."
- Conflict, unresolved: the previous store recorded attempt_01 as 6/7 with FAIL `M1.boundary`, citing a header. The session file present now shows 7/7 and no failure. Neither claim can be confirmed from the files here, so the M1 pass/fail result is unverified.
- The previous store also cited `002-M1-attempt_02.md` (10 turns, 7/7). That file is not in `sessions/`, so its claims are kept only as reported and are marked unverified in other files.
- The M1 spec file is not in the workspace. The only spec text is the AC-1.1 excerpt quoted in the previous store, which came from the missing attempt_02 transcript.

## workflow.md
# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- A session with 0 turns: keep only its header and verdict. Do not infer steps or fixes from it.
- Reported M1 sequence (unverified here, from the missing attempt_02 transcript): fix the comparison in `decision.py`, regenerate `handoff.json` from `source.json` with `decision` added, then rerun the verifier.
- Reported in attempt_02 (observed choice, not a requirement): Python was run via `exec` so no `__pycache__` was written.
