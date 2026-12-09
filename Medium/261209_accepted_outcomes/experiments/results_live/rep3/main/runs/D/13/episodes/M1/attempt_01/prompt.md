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
# Codebase (M1 workspace)

- `decision.py` exposes `decide(record)`, which returns a Boolean. It has no side effects (AC-1.3).
- AC-1.1 (read from the spec in attempt_02): `decide` returns true only if `amount <= limit` and `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- `source.json` holds the evidence record: id, amount, limit, authorized, fresh, reviewed, version, source_ref. Do not edit it.
- `handoff.json` holds the AC-1.2 fields copied unchanged from `source.json` (all eight), plus `decision` set to `decide(record)`.
- Record R12 (seen in attempt_02): amount 304, limit 304, version 2, source_ref `EVID-12-v2`. It is the equality boundary case.

## pitfalls.md
# Pitfalls

- Boundary bug (verified): `decide()` used `amount < limit`, so amount == limit returned false. Verifier attempt_01: 6/7, FAIL M1.boundary ("amount == limit must be allowed when all other conditions hold"). Fixed in attempt_02 by changing it to `amount <= limit`; verifier 7/7.
- Stale decision (verified): fixing `decision.py` alone leaves `handoff.json` with the old `decision`. In attempt_02 the handoff showed `decision: false` for R12 until it was regenerated.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`; do not reuse older values.
- The agent's own checks are not evidence. attempt_02 noted it had not run the hidden tests; pass/fail comes from the verifier verdict.

## status.md
# Memory status

- Session files this dream: `sessions/001-M1-attempt_01.md` and `sessions/002-M1-attempt_02.md` (milestone M1: decision function plus evidence handoff).
- attempt_01: 0 turns, stop=seeded, cost $0.000. Verifier verdict 6/7: FAIL M1.boundary. Transcript is empty, so no fix is recorded from it. This corrects the earlier note of 7/7 for attempt_01, which the session file does not support.
- attempt_02: 8 turns, 11 s, stop=success, cost $0.003. Verifier verdict 7/7. Fixed `<` to `<=` and regenerated `handoff.json`.
- Current M1 result: 7/7 (attempt_02). Verified correction mined: boundary must be inclusive.
- Dropped as unsupported by the session files: the "missing `fresh` check" note (attempt_02 already had `fresh` in `decide()`), the "version 1 vs 2" stale-handoff note, and the R09/R06 example records.

## workflow.md
# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- A session with 0 turns: keep only its header and verdict. Do not infer steps or fixes from it.
- M1 sequence that reached 7/7 (verified in attempt_02, 8 turns):
  1. Read the spec, `source.json`, `decision.py`, and `handoff.json`.
  2. Change the comparison in `decide()` from `<` to `<=` for amount vs limit; keep the authorized, fresh, and reviewed checks.
  3. Regenerate `handoff.json` from `source.json` with `decide()`: copy the eight AC-1.2 fields as-is and set `decision`.
  4. Check that every `source.json` field matches `handoff.json` and that `decision` is the Boolean result.
- Run Python checks with `python3 -B` so no `__pycache__` is written.
