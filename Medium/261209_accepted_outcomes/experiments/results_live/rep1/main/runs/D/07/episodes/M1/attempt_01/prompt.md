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
## handoff.md
# handoff.json (M1)

## Rule
- Generate handoff.json from source.json; do not hand-edit it.
- Procedure (used in attempt_02): load source.json, copy every field unchanged, set `decision = decide(source)`, write indented JSON with a trailing newline.

## Verify
- Every source key equals its handoff value.
- handoff keys == source keys + `decision`.
- Check decide() on the boundary and failing cases (see pitfalls.md).

## Observed
- Before the fix, attempt_02's handoff.json had `"decision": false` at amount == limit (202 == 202). This was the boundary bug. After the fix and regeneration it is `true`.
- Version drift (`version: 0` vs source `1`) is NOT supported by the transcript, which shows both at 1. Dropped.
- Command used: `python3 -B -c "..."` with `sys.path.insert(0,'.')`. `-B` avoids writing `__pycache__`.

## pitfalls.md
# Pitfalls (verified corrections only)

## M1 decide() boundary (SPEC AC-1.1)
- Required: `decide(record)` returns true only if `amount <= limit` AND `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- Verified pitfall: using strict `amount < limit` rejects `amount == limit`. The verifier flagged this as `M1.boundary` (attempt_01 session file: 6/7, FAIL M1.boundary).
- Verified fix: change `<` to `<=` in decision.py. After this change attempt_02 verified 7/7 (session file header).
- Check cases: amount == limit -> true; amount > limit -> false; reviewed=False -> false; fresh=False -> false; authorized=False -> false.
- The attempt_02 transcript shows decide() already checked all four flags, so the earlier "missing fresh" note is not supported and is dropped.

## session_log.md
# Session log: M1 release-decision recommendation

## M1, attempt_01
- Executor: 0 turns, stop=seeded, no transcript.
- Verifier (session file): 6/7 passed. FAIL M1.boundary (amount == limit must be allowed).
- The earlier 7/7 note conflicts with the session file; the session file wins. The earlier "M1.evidence_fidelity" and "M1.evidence_fields" notes are unsupported and dropped.

## M1, attempt_02
- Executor: 10 turns, stop=success, 13 s.
- Changed `decision.py`: `<` to `<=`. Regenerated handoff.json; decision went from false to true.
- Self-checks passed; the agent did not run the verifier.
- Verifier (session file): 7/7 passed.

## Open
- The per-check verdict for attempt_02 is only in the session header; no verifier log is present.
