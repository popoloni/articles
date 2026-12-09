# Milestone M1 (release-decision recommendation)

## Verified status (from session files on disk)
- Only one session file exists: `001-M1-attempt_01`. Executor: 0 turns, 0 s, stop=seeded, no transcript. Verifier after this attempt: 4/4 passed.
- The store's earlier claim that this attempt was 3/4 with FAIL M1.boundary is not supported by the session file. The file says 4/4. The 3/4 claim is not carried forward.
- The store also cites a "session 002 / attempt_02" (11 turns, 4/4). No such file is in `sessions/`, so those details are unverified and are not treated as lessons here.
- Net: no session on disk shows M1 implemented. The only passing verdict has no transcript and no executor work.

## Spec facts (AC-1.1, as quoted in the store)
- `decide(record)` returns true only if `amount <= limit`, `authorized`, `fresh`, and `reviewed` are all true. Equality is allowed.
- Source of this quote is the store, not a session on disk. Re-check against the spec before relying on it.

## Unverified store claims (not curated as lessons)
- Session 002 correction: `decision.py` used `amount < limit` and was changed to `<=`.
- Session 002 correction: `handoff.json` had a stale `decision: false` for R12 (amount 304 = limit 304) and was regenerated.
