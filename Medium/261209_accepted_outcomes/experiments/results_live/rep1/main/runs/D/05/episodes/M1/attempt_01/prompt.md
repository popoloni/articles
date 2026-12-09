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
# Pitfalls (verified corrections only)

## M1 decide() and handoff.json
- Verified fix (M1 attempt_02, verifier 7/7): the pre-edit `decide` checked `amount <= limit`, `authorized`, and `reviewed`, but ignored `fresh`. The fix added `fresh`. Required result: true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true (SPEC AC-1.1).
- Keep `<=`: AC-1.1 allows equality. Check these cases: amount == limit gives true; amount > limit gives false; reviewed=False gives false; fresh=False gives false.
- Verified failure (M1 attempt_01, verifier 6/7): FAIL `M1.evidence_fidelity` ("preserve the current source record exactly"). That attempt recorded 0 executor turns, so no transcript shows the cause.
- Pattern across both attempts: handoff.json drifted from source.json (attempt_02 had `version: 0` where source.json has `version: 1`). Generate handoff.json from source.json; do not hand-edit it.

## Regenerating handoff.json (verified in attempt_02 transcript)
- Load source.json, copy every field, add `decision = decide(source)`, write indented JSON with a trailing newline.
- Verify: every source key equals the handoff value; handoff keys == source keys + `decision`.
- Working command: `python3 -B`, with `sys.path.insert(0, '.')` before `from decision import decide`. It printed `handoff ok`.

## session_log.md
# Session log: M1 release-decision recommendation

## M1, attempt_01
- Executor: 0 turns, stop=seeded. No agent transcript.
- Verifier: 6/7 per `sessions/001-M1-attempt_01.md`. FAIL `M1.evidence_fidelity` only.
- Dropped as unconfirmed: the earlier "5/7 with M1.evidence_fields" and "6/7 with M1.boundary" notes. Neither appears in the session file.

## M1, attempt_02
- Executor: 10 turns, stop=success. Run time differs between notes (12 s in the session file, 18 s in an earlier note), so it is not recorded here.
- Transcript corrections to earlier notes:
  - `decide` was missing `fresh`, not `reviewed`. `reviewed` was already checked before the edit.
  - `handoff.json` had a stale `version: 0` (source.json has 1). `reviewed` was already present in it.
  - The `<` to `<=` change is not in the transcript; `<=` was already there.
  - `__pycache__` was avoided with `python3 -B`, not removed.
- Verifier: 7/7 passed. This is the verified correction; see `pitfalls.md`.

## Open questions
- The claim that the store was empty (0 files) before this dream is unverified against store history, so it is not recorded.
