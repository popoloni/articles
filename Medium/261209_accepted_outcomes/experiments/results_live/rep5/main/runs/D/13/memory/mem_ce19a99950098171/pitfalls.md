# Pitfalls (verified corrections only)

## Equality boundary: use `<=`, not `<` (spec requirement; fix not confirmed by a transcript here)
- AC-1.1 as quoted in earlier notes: `decide(record)` is true only if `amount <= limit` and `authorized`, `fresh`, `reviewed` are all true. Equality is allowed.
- The earlier claim that attempt_01 failed with 6/7 (FAIL M1.boundary) and that a `<=` fix raised it to 7/7 is NOT supported by sessions/001-M1-attempt_01.md, which records "Verifier after this attempt: 7/7 passed". Treat the 6/7 history as unverified.
- Keep each of the four checks explicit. Do not assume one flag implies another.

## Evidence contract
- attempt_01: executor seeded, 0 turns, no transcript. Only the recorded verifier verdict (7/7 passed) exists.
- The attempt_02 session (12 turns, 7/7) cited by earlier notes is not present in sessions/ in this run.
- Check that handoff.json carries every source key with the same value as source.json.
