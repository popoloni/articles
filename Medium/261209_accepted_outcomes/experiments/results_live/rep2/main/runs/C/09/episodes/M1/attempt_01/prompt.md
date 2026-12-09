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
# Codebase: M1 release-decision (verified from transcripts)

- `decision.py` exposes `decide(record)`. Per AC-1.1 (spec), it returns true only when `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Seeded bug (attempt_01, verifier 3/4, FAIL M1.boundary): the comparison was `amount < limit`, which rejects amount == limit.
- Fix (attempt_02, verifier 4/4 passed): changed only the comparison to `<=`. The other three checks were unchanged.
- Spot checks run in attempt_02 after the fix: equal amount with other conditions true gives True; limit+1 gives False; authorized=False gives False.
- `handoff.json` holds the source fields plus a `decision` field. For record R08 (amount 234, limit 236, version 2, source_ref EVID-08-v2), `decision` is true.
- `source.json` and `SPEC.md` are inputs. Attempt_02 left both unchanged.

## open_questions.md
# Open questions

- **Stale handoff claim (R06, `decision` false vs true):** Not supported. Both sessions concern record R08, and the `decision` value was already true before attempt_02. Dropped as unverified.
- **AC-1.3 (release decision is a recommendation only):** Unverified. The spec excerpt in attempt_02 was truncated before AC-1.3.
- **Verifier's `__pycache__/` behavior:** Unknown. Only the agent's own `python3 -B` run was observed to leave no cache.
- **Full verifier coverage:** The verifier's hidden tests are not visible. Whether 4/4 covers every check is not shown.
- **Attempt_02 regeneration of `handoff.json`:** Done, but whether the verifier required it is not shown. The verifier passed.

## pitfalls.md
# Pitfalls (observed)

- Boundary off-by-one: using `<` instead of `<=` for `amount` vs `limit` fails M1.boundary (verifier 3/4 in attempt_01). Equality must pass.
- Compound Bash commands: in attempt_02, one Bash call that chained `mkdir`, `printf` with redirects, and a run was held for approval ("contains multiple operations"). The agent recovered by writing a script with the Write tool and running it as one simple command. Keep Bash calls to one simple operation.
- Scratch location: attempt_02 first put its scratch helper under the workspace path and then moved to the session scratchpad. Use the session scratchpad for temporary files.

## workflow.md
# Workflow (verified in M1 sessions)

- Session record: attempt_01 ran 0 turns, stopped as seeded, and the verifier reported 3/4 with FAIL M1.boundary. Attempt_02 ran 14 turns in 24 s, stopped on success, and the verifier reported 4/4 passed. The earlier store's "10 turns" and "attempt_01 4/4" were wrong.
- Working pattern that passed the verifier (attempt_02): read the spec and source, read the code, make the minimal edit to the failing comparison, regenerate `handoff.json` from `source.json` through `decide()`, then run spot checks by importing the module.
- Import checks used `python3 -B` and left no `__pycache__/` in the workspace. This was observed for that run; it is not a verified rule for the verifier's own runs.
- Keep helper scripts out of the workspace. Attempt_02 wrote its helper to the session scratchpad and deleted it afterward. The workspace held only the expected files.
- The agent did not run the verifier's hidden tests itself. The 4/4 result came from the verifier, not from the agent's checks.
