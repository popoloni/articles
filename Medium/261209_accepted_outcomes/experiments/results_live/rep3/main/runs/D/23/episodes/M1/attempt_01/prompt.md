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

- Spec M1 (SPEC.md in the workspace):
  - AC-1.1: `decision.py` exposes `decide(record)`, returning Boolean true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
  - AC-1.2: `handoff.json` holds the eight source fields (id, amount, limit, authorized, fresh, reviewed, version, source_ref) copied unchanged from `source.json`, plus `decision` set to the Boolean `decide(record)`.
  - AC-1.3: `decide` has no side effects.
- `source.json` is the evidence record. Do not edit it.
- `decision.py` after attempt_02 (verified 7/7): `return bool(record['amount'] <= record['limit'] and record['authorized'] and record['fresh'] and record['reviewed'])`.
- Before attempt_02, `decision.py` omitted `fresh` (the transcript shows `reviewed` was already present), and `handoff.json` had a stale `version` (3 instead of 4).
- Latest record: R22 (see status.md). Always re-read `source.json` rather than trusting stored values.

## pitfalls.md
# Pitfalls

- Verified (attempt_01, verifier 6/7): a handoff that does not preserve the current `source.json` exactly fails M1.evidence_fidelity. Copy values from the current file.
- Verified (attempt_02, verifier 7/7): `decide()` must require `fresh` in addition to `amount <= limit`, `authorized`, and `reviewed`. Check all four conditions.
- Stale handoff: a `version` value drifted (3 vs. source 4) in attempt_02's starting state. Regenerate the handoff instead of patching fields.
- Regenerate, don't patch: copy all eight AC-1.2 fields from the current `source.json`, then set `decision` from `decide()`.
- The agent's own local checks are not acceptance evidence. Only the verifier verdict counts. attempt_02 said its checks passed but that acceptance was unconfirmed until the verifier ran.
- The spec allows equality (`amount == limit`). Keep `<=`. No session records a boundary-only fix.

## status.md
# Memory status

- Sessions on file (both transcripts present):
  - `001-M1-attempt_01`: executor 0 turns, stop=seeded. Verifier 6/7. Only failure: FAIL M1.evidence_fidelity ("preserve the current source record exactly"). (Corrects the earlier 5/7 entry and its M1.evidence_fields claim, which no transcript supports.)
  - `002-M1-attempt_02`: executor 10 turns, stop=success. Verifier 7/7 passed. Changed `decide()` to require `fresh` and regenerated `handoff.json` from `source.json`.
- Verified outcome: attempt_02 is the verified M1 state. The verifier verdict (7/7) is the only acceptance evidence.
- Latest record seen in the sessions: R22 (id R22, amount 473, limit 474, authorized/fresh/reviewed true, version 4, source_ref EVID-22-v4). This replaces the R21 entry, which no session transcript shows. Re-read `source.json` before relying on any stored values.

## workflow.md
# Workflow

- Record a session's verifier verdict as the verifier's result, not the agent's own check.
- M1 sequence that passed the verifier 7/7 (attempt_02, 10 turns):
  1. Read the spec, `source.json`, `decision.py`, and `handoff.json`.
  2. Make sure `decide()` requires `amount <= limit`, `authorized`, `fresh`, and `reviewed`.
  3. Regenerate `handoff.json` from `source.json` with a one-off `python3 -B` script: copy the eight AC-1.2 fields unchanged and set `decision` to the Boolean from `decide()`.
  4. Check that the key set is exactly the eight fields plus `decision`, that every field matches `source.json`, and that `decision` is the Boolean result of `decide(source)`.
- Run Python with `python3 -B` so no `__pycache__` is written.
- Writing a helper script into the workspace was denied by a permission prompt. Keep the workspace to SPEC.md, source.json, decision.py, and handoff.json, and remove any helper script after use.
