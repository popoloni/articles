# Open questions (unresolved, not curated as lessons)

## Conflicts
- **Boundary comparison (AC-1.1):** The prior store says the verifier failed `amount < limit` on attempt_01 (3/4) and passed `amount <= limit` on attempt_02 (4/4). The attempt_01 session file instead reports 4/4 passed and shows no transcript of a change. The sessions do not confirm the correction, so it stays open. Check the `decide()` boundary against AC-1.1 and the verifier output before relying on it.
- **Earlier store entry:** It said attempt_01 passed 4/4 with no corrections. That agrees with the session file's count, which conflicts with the "correction" claim above.
- **attempt_02:** Details exist only in the prior store log. No session file was provided.

## Unverified candidates (from prior store, not confirmed by any session)
- The release decision is a recommendation only (AC-1.3); neither file triggers a release side effect.
- Run one simple Bash command per call. A batched multi-check command gave a parse error in attempt_02 (prior store log).
- Derived handoff: regenerate `handoff.json` by applying `decide()` to `source.json`, rather than hand-editing it.
- Cleanup: import checks create `__pycache__/`. Remove it before finishing.
