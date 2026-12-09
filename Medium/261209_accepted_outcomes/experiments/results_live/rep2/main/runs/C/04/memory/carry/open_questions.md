# Open questions (unresolved conflicts, not curated as lessons)

- **Boundary comparison (AC-1.1):** The prior store says the verifier failed `amount < limit` on attempt_01 (3/4) and passed `amount <= limit` on attempt_02 (4/4). The attempt_01 session file instead reports verifier 4/4 passed, and it has no transcript showing the change. Because the sessions do not confirm this correction, it is not recorded as a verified lesson. Check the `decide()` boundary against AC-1.1 and the verifier output before relying on it.
- **attempt_02:** Its details exist only in the prior store log. No session file for it was provided.
- **Earlier store entry:** It said attempt_01 passed 4/4 and that no corrections existed. The current session file agrees with that count, which makes the "correction to prior store" note above contradictory.
