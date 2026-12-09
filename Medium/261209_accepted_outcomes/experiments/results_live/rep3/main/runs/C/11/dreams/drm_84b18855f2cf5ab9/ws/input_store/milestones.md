# Milestone M1 (release-decision recommendation)

## Verified status (from session files only)
- Session 001, attempt_01: executor 0 turns, 0 s, stop=seeded, no transcript. Verifier after this attempt: 4/4 passed (session header).
  - The earlier store claim of 3/4 with FAIL M1.boundary is contradicted by the session file and is not carried forward.
- Session 002, attempt_02: no session file exists in sessions/. The store's record (10 turns, 18 s, verifier 4/4) is UNVERIFIED and not carried as fact.
- Open question: a 0-turn executor run with a 4/4 verifier verdict does not show that any work was done. Check the artifacts, not only the verdict.

## Boundary rule (AC-1.1, spec as recorded in store)
- `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Any claim that `decision.py` was corrected from `<` to `<=` is unverified (no session file); do not treat it as a confirmed correction.

## Evidence handoff (AC-1.2)
- Store-only claim (unverified): generate `handoff.json` from `source.json` by copying the record and adding `decision = decide(record)`.

## Spec facts
- AC-1.3: `decision.py` and `handoff.json` perform no release action; `decide()` only computes a Boolean.

## Dropped
- R06 claim (amount 202 = limit 202, stale `decision: false` regenerated to `true`): not in any session file. Dropped.
