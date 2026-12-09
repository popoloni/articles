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

- `decision.py` exposes `decide(record)`. Verified (attempt_02 transcript): it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true.
- `handoff.json` holds the source fields from `source.json` (`id`, `amount`, `limit`, `authorized`, `fresh`, `reviewed`, `version`, `source_ref`) plus a `decision` field produced by `decide()` on `source.json`.
- `source.json` and `SPEC.md` are inputs and must not be modified.
- SPEC.md AC-1.1 (read in attempt_02): `decide` returns true only if `amount <= limit`, `authorized`, `fresh`, `reviewed` are all true; equality is allowed.
- Before the fix, `decision.py` used `amount < limit`, which made the R18 handoff (amount 406 = limit 406) write `"decision": false`. The fixed file gives `true`.

## open_questions.md
# Open questions

- **AC-1.3 (release decision is a recommendation only, no side effects):** still unverified. The SPEC.md excerpt in the attempt_02 transcript was truncated, so this cannot be checked.
- **`__pycache__/` behavior:** unknown. The agent used `python3 -B` and no cache appeared in its listing; no run tested this directly.
- **Coverage:** only M1 has been seen. Only attempt_01 (0 turns, verifier 3/4) and attempt_02 (10 turns, verifier 4/4) are on record.

## pitfalls.md
# Pitfalls

- **Boundary bug (verified):** `decide` used a strict `<` between `amount` and `limit`, so equal amounts were rejected. The verifier flagged `M1.boundary` ("amount == limit must be allowed when all other conditions hold"). Equal amounts must return true.
- **attempt_01 verdict (from the session file, which supersedes the older note):** verifier 3/4, FAIL M1.boundary. That attempt ran 0 turns and made no edit, so the failure stands as seeded.
- **Hand-edited handoff risk:** `handoff.json` must be regenerated from `source.json` through `decide()`. Do not hand-edit the `decision` value.
- **Passing the spot checks is not the pass criterion.** attempt_02 ran its own checks, but the verifier's verdict (4/4) decides.

## workflow.md
# Workflow (M1 sessions)

Verified sequence (attempt_02, 10 turns, verifier 4/4):
1. Read SPEC.md, source.json, decision.py, and handoff.json.
2. Change the failing comparison in `decision.py` from `<` to `<=`, with a minimal edit.
3. Regenerate `handoff.json` from `source.json` via `decide()`, running Python with `python3 -B` so no `__pycache__` is written.
4. Spot-check: equal amounts pass; amount above limit, unauthorized, stale, and unreviewed each fail.
5. Leave SPEC.md and source.json unchanged.

The verifier's verdict is the pass criterion. Your own spot checks are supporting evidence only.
Only one session with a transcript shows an edit, so no broader cross-session pattern is established yet.
