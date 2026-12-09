# Pitfalls (verified corrections only)

## Stale handoff evidence fails the verifier (verified)
- Verifier after attempt_01 (sessions/001-M1-attempt_01.md): 6/7 passed; FAIL M1.evidence_fidelity ("stale or missing evidence: preserve the current source record exactly").
- Attempt_01 has no transcript (0 turns, seeded), so its cause rests on the verdict alone.
- Attempt_02 transcript: handoff.json had `version: 2` while source.json had `version: 3`. Regenerating handoff.json from source.json fixed it.

## Missing `fresh` check in decide() (transcript-verified)
- Attempt_02's starting `decide()` checked `amount <= limit`, `authorized`, `reviewed` but not `fresh`. Adding `fresh` was fixed before the verifier's 7/7 verdict.

## Local checks are not the hidden verifier (verified)
- Attempt_02 ran local checks only and said so. The hidden verifier's result is known only from the recorded verdict.

## `python3 -I` breaks `import decision` (observed)
- Attempt_02's inline `python3 -I -B -c "import decision"` exited 1. The agent loaded decision.py with `exec` instead, and that worked. The traceback is truncated, so the cause is the agent's attribution.
